from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
import uvicorn

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text


from core.database import engine, get_db, Base
from core.models import InferenceJob
from core.schemas import JobCreate, JobResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("System booting... Connecting to database ans loding ML models")

    try:
        async with engine.begin() as conn:
            print("Ensuring database tables exists..")
            await conn.run_sync(Base.metadata.create_all)
            print("Database ready.")
    except Exception as e:
        print(f"FAILED to connect to database: {e}")

    yield

    print("System shutting down.. Cleaning up connections")
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Distributed AI Inference Engine",
        version="1.0.0",
        lifespan=lifespan
    )

    @app.get("/health")
    async def health_check():
        return { "status": "operational", "system": "healthy"}

    @app.post("/jobs", response_model=JobResponse, status_code=201)
    async def create_inference_job(
            job_in: JobCreate,
            db: AsyncSession = Depends(get_db)
    ):
        new_job = InferenceJob(
            model_name= job_in.model_name,
            prompt=job_in.prompt
        )

        db.add(new_job)
        await db.commit()
        await db.refresh(new_job)

        return new_job

    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
