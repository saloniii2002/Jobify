"""Pydantic schemas for Saved Jobs."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class SaveJobRequest(BaseModel):
    notes: Optional[str] = None


class UpdateStatusRequest(BaseModel):
    status: str
    notes: Optional[str] = None


class SavedJobResponse(BaseModel):
    id: int
    job_id: int
    status: str
    notes: Optional[str] = None
    saved_at: datetime
    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None
    application_url: Optional[str] = None
    match_score: Optional[float] = None

    model_config = {"from_attributes": True}
