from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.core.deps import get_current_user, get_db
from app.schemas.job import JobResponse, PaginatedJobsResponse
from app.models.job import Job
from app.services.job_fetcher import sync_all_sources_sync

router = APIRouter()

@router.post("/sync", response_model=dict, tags=["Job Discovery"]) 
async def sync_jobs(current_user = Depends(get_current_user)):
    # Only admin users can trigger a sync (optional, but good practice)
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin users can sync jobs")
    try:
        summary = sync_all_sources_sync()
        return summary
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@router.get("/", response_model=PaginatedJobsResponse, tags=["Job Discovery"]) 
def list_jobs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    query = db.query(Job).filter(Job.is_active == True)  # noqa: E712
    total = query.count()
    jobs: List[Job] = query.offset((page - 1) * size).limit(size).all()
    items = [JobResponse.from_orm(job) for job in jobs]
    return PaginatedJobsResponse(total=total, page=page, size=size, items=items)

@router.get("/{job_id}", response_model=JobResponse, tags=["Job Discovery"]) 
def get_job(job_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    job = db.query(Job).filter(Job.id == job_id, Job.is_active == True).first()  # noqa: E712
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse.from_orm(job)
