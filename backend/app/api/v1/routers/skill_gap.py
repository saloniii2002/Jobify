"""Skill Gap Analysis API Router."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.skill_gap import SkillGapAnalysis, LearningRoadmap, RoadmapItem
from app.schemas.skill_gap import SkillGapRequest, SkillGapResponse, RoadmapItemSchema
from app.services.skill_gap_service import analyze_skill_gap

router = APIRouter()


@router.post("/analyze", response_model=SkillGapResponse, status_code=status.HTTP_200_OK)
def analyze_gap(
    payload: SkillGapRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyse skill gap for the authenticated user against a target role."""
    result = analyze_skill_gap(
        user_id=current_user.id,
        target_role=payload.target_role,
        db=db,
    )
    return SkillGapResponse(
        target_role=result["target_role"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
        priority_skills=result["priority_skills"],
        readiness_pct=result["readiness_pct"],
        learning_roadmap=[
            RoadmapItemSchema(**item) for item in result["learning_roadmap"]
        ],
    )


@router.get("/", response_model=SkillGapResponse, status_code=status.HTTP_200_OK)
def get_latest_analysis(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the latest skill gap analysis for the authenticated user."""
    analysis: SkillGapAnalysis = (
        db.query(SkillGapAnalysis)
        .filter(SkillGapAnalysis.user_id == current_user.id)
        .order_by(SkillGapAnalysis.created_at.desc())
        .first()
    )
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No skill gap analysis found for this user.",
        )

    # Reconstruct matched_skills: not stored directly — re-derive from resume vs role
    # We store missing_skills; matched_skills = role_skills - missing_skills
    # For the GET response, re-run the analysis service to get a consistent response
    result = analyze_skill_gap(
        user_id=current_user.id,
        target_role=analysis.target_role,
        db=db,
    )
    return SkillGapResponse(
        target_role=result["target_role"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
        priority_skills=result["priority_skills"],
        readiness_pct=result["readiness_pct"],
        learning_roadmap=[
            RoadmapItemSchema(**item) for item in result["learning_roadmap"]
        ],
    )
