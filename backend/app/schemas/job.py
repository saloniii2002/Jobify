from pydantic import BaseModel, HttpUrl, ConfigDict
from typing import Optional, List, Any
from datetime import date, datetime

class JobBase(BaseModel):
    title: str
    company: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    experience_required: Optional[str] = None
    job_type: Optional[str] = "full-time"
    salary_range: Optional[str] = None
    posted_date: Optional[date] = None
    application_url: str
    is_active: bool = True

class JobResponse(JobBase):
    id: int
    source_id: int
    external_id: str
    fetched_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_orm(cls, obj: Any):
        return cls.model_validate(obj)

class PaginatedJobsResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[JobResponse]
