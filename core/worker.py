import time
from celery import Celery
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Import our synchronous DB tools and our Model
from .database import SyncSessionLocal
from .models import InferenceJob

celery_app = Celery(
    "inference_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

@celery_app.task(name="run_inference")
def run_inference_task(job_id: str, model_name: str, prompt: str):
    """
    This function runs in a completely separate process!
    Because it's isolated, we can use blocking code like time.sleep()
    or heavy CPU-bound machine learning calculations without slowing down the web API.
    """
    print(f"[{job_id}] Picked up job from Redis queue. Model: {model_name}")
    
    # 1. Update status to 'processing'
    with SyncSessionLocal() as db:
        job = db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
        if job:
            job.status = "processing"
            db.commit()

    # 2. SIMULATE HEAVY AI WORKLOAD (e.g., loading model weights, generating text)
    time.sleep(10) # Simulating a 10-second generation process
    
    # Mock AI response payload
    mock_ai_result = {
        "text": f"Here is your highly intelligent response regarding: '{prompt}'",
        "tokens_used": 142,
        "finish_reason": "stop"
    }
    
    # 3. Save the result to the database and mark as completed
    with SyncSessionLocal() as db:
        job = db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
        if job:
            job.status = "completed"
            job.result = mock_ai_result
            db.commit()
            
    print(f"[{job_id}] Inference complete and database updated!")
    return job_id
