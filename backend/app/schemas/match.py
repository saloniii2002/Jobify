from pydantic import BaseModel
from typing import List, Optional

class JobMatchItem(BaseModel):
    job_id: int
    title: str
    company: Optional[str] = None
    match_score: float  # percentage 0-100
    matched_skills: List[str] = []
    missing_skills: List[str] = []

class JobMatchResponse(BaseModel):
    total: int
    page: int = 1
    size: int = 10
    items: List[JobMatchItem]
