from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.schemas.profile import ProfileUpdateRequest, ProfileResponse
from app import models

router = APIRouter()


@router.get("", response_model=ProfileResponse)
@router.get("/", response_model=ProfileResponse)
def get_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Get the authenticated candidate's profile."""
    profile = (
        db.query(models.CandidateProfile)
        .filter(models.CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        # Auto-create if missing (safety net)
        profile = models.CandidateProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.put("", response_model=ProfileResponse)
@router.put("/", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Update the authenticated candidate's profile."""
    profile = (
        db.query(models.CandidateProfile)
        .filter(models.CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        profile = models.CandidateProfile(user_id=current_user.id)
        db.add(profile)

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile
