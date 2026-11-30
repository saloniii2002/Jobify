from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class ProfileUpdateRequest(BaseModel):
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    preferred_location: Optional[str] = None
    preferred_job_type: Optional[str] = None
    skills_summary: Optional[str] = None
    bio: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None

class ProfileResponse(BaseModel):
    id: int
    user_id: str
    target_role: Optional[str]
    experience_level: Optional[str]
    preferred_location: Optional[str]
    preferred_job_type: Optional[str]
    skills_summary: Optional[str]
    bio: Optional[str]
    linkedin_url: Optional[str]
    github_url: Optional[str]
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}
