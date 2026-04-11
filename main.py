from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
import uvicorn
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
import asyncio
from fastapi import WebSocket, WebSocketDisconnect

from core.database import engine, get_db, Base
from core.models import InferenceJob
from core.schemas import JobCreate, JobResponse

from core.worker import run_inference_task

from core.security import MetricsMiddleware, rate_limiter

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("System booting...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

def create_app() -> FastAPI:
    app = FastAPI(title="Distributed AI Inference Engine", lifespan=lifespan, dependencies=[Depends(rate_limiter)])

    app.add_middleware(MetricsMiddleware)

    @app.get("/health")
    async def health_check():
        return {"status": "operational"}

    @app.post("/jobs", response_model=JobResponse, status_code=201)
    async def create_inference_job(job_in: JobCreate, db: AsyncSession = Depends(get_db)):
        new_job = InferenceJob(model_name=job_in.model_name, prompt=job_in.prompt)
        
        db.add(new_job)
        await db.commit()
        await db.refresh(new_job)
        
        run_inference_task.delay(str(new_job.id), new_job.model_name, new_job.prompt)
        
        return new_job

    @app.get("/jobs/{job_id}", response_model=JobResponse)
    async def get_job_status(job_id: str, db: AsyncSession = Depends(get_db)):
        """
        Allows the client to poll for the result of their inference job.
        """
        result = await db.execute(select(InferenceJob).where(InferenceJob.id == job_id))
        job = result.scalar_one_or_none() # Grab the first result, or None
        
        if not job:
            raise HTTPException(status_code=404, detail="Inference job not found")
            
        return job

    @app.websocket("/ws/jobs/{job_id}")
    async def websocket_job_status(
            websocket: WebSocket,
            job_id: str,
            db: AsyncSession = Depends(get_db)
    ):
        await websocket.accept()

        try:
            while True:
                result = await db.execute(select(InferenceJob).where(InferenceJob.id == job_id))
                job = result.scalar_one_or_none()

                if not job:
                    await websocket.send_json({"error": "Job Not Found"})
                    await websocket.close()
                    break
                await websocket.send_json({
                    "id": job.id,
                    "status": job.status,
                    "result": job.result
                })

                if job.status in ["completed", "failed"]:
                    await websocket.close()
                    break

                await asyncio.sleep(1)

        except WebSocketDisconnect:
            print(f"Client dropped the connection for job {job_id}")

    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
