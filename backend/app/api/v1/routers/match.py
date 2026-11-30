from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.core.deps import get_current_user, get_db
from app.schemas.match import JobMatchResponse, JobMatchItem
from app.services import job_matcher

router = APIRouter()

@router.get("/", response_model=JobMatchResponse)
def get_job_matches(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return paginated job matches for the authenticated candidate.

    The service recomputes matches on each request to ensure latest resume
    and job data are considered. Results are sorted by descending similarity.
    """
    try:
        matches = job_matcher.compute_matches_for_user(str(current_user.id), db)
    except ValueError:
        # Candidate has no uploaded/parsed resume yet — return clean empty result
        return JobMatchResponse(total=0, page=page, size=size, items=[])
    total = len(matches)
    start = (page - 1) * size
    end = start + size
    page_items = matches[start:end]
    items: List[JobMatchItem] = [JobMatchItem(**m) for m in page_items]
    return JobMatchResponse(total=total, page=page, size=size, items=items)
