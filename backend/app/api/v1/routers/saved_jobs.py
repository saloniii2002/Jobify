"""Saved Jobs API Router."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.saved_job import SavedJob
from app.models.job import Job
from app.models.job_match import JobMatch
from app.schemas.saved_job import SaveJobRequest, UpdateStatusRequest, SavedJobResponse

router = APIRouter()

VALID_STATUSES = {"saved", "applied", "assessment", "interview", "offered", "rejected", "withdrawn"}


def _build_response(saved: SavedJob, job: Optional[Job], match_score: Optional[float]) -> SavedJobResponse:
    return SavedJobResponse(
        id=saved.id,
        job_id=saved.job_id,
        status=saved.status,
        notes=saved.notes,
        saved_at=saved.saved_at,
        job_title=job.title if job else None,
        company=job.company if job else None,
        location=job.location if job else None,
        job_type=job.job_type if job else None,
        application_url=job.application_url if job else None,
        match_score=match_score,
    )


@router.post("/{job_id}/save", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
def save_job(
    job_id: int,
    payload: SaveJobRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save a job for the authenticated user."""
    # Verify job exists
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    # Check already saved
    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Job is already saved.",
        )

    saved = SavedJob(
        user_id=current_user.id,
        job_id=job_id,
        status="saved",
        notes=payload.notes,
    )
    db.add(saved)
    try:
        db.commit()
        db.refresh(saved)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Job is already saved.")

    # Fetch match score if available
    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id, JobMatch.job_id == job_id)
        .first()
    )
    match_score = float(match.match_score) if match else None
    return _build_response(saved, job, match_score)


@router.patch("/{saved_id}/status", response_model=SavedJobResponse)
def update_saved_job_status(
    saved_id: int,
    payload: UpdateStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update the status of a saved job."""
    if payload.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status '{payload.status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}.",
        )

    saved = (
        db.query(SavedJob)
        .filter(SavedJob.id == saved_id, SavedJob.user_id == current_user.id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found.")

    saved.status = payload.status
    if payload.notes is not None:
        saved.notes = payload.notes
    db.commit()
    db.refresh(saved)

    job = db.query(Job).filter(Job.id == saved.job_id).first()
    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id, JobMatch.job_id == saved.job_id)
        .first()
    )
    match_score = float(match.match_score) if match else None
    return _build_response(saved, job, match_score)


@router.delete("/{saved_id}", status_code=status.HTTP_200_OK)
def remove_saved_job(
    saved_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a job from the user's saved list."""
    saved = (
        db.query(SavedJob)
        .filter(SavedJob.id == saved_id, SavedJob.user_id == current_user.id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found.")

    db.delete(saved)
    db.commit()
    return {"detail": "Saved job removed.", "id": saved_id}


@router.get("/", response_model=List[SavedJobResponse])
def list_saved_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all saved jobs for the authenticated user, joined with Job data."""
    saved_jobs = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.saved_at.desc())
        .all()
    )

    results: List[SavedJobResponse] = []
    for saved in saved_jobs:
        job = db.query(Job).filter(Job.id == saved.job_id).first()
        match = (
            db.query(JobMatch)
            .filter(JobMatch.user_id == current_user.id, JobMatch.job_id == saved.job_id)
            .first()
        )
        match_score = float(match.match_score) if match else None
        results.append(_build_response(saved, job, match_score))

    return results
