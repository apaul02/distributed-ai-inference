from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class JobCreate(BaseModel):
    model_name: str = Field(..., description="The requested ML model, e.g., 'gpt-5' or 'claude-4.6'")
    prompt: str = Field(..., min_length=2, max_length=5000)

class JobResponse(BaseModel):
    id: str
    model_name: str
    status: str
    prompt: str
    result: Optional[dict] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
