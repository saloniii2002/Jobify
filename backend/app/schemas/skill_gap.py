"""Pydantic schemas for Skill Gap Analysis."""
from typing import List, Literal
from pydantic import BaseModel


class SkillGapRequest(BaseModel):
    target_role: str


class RoadmapItemSchema(BaseModel):
    skill: str
    priority: Literal["high", "medium", "low"]
    resources: List[str]


class SkillGapResponse(BaseModel):
    target_role: str
    matched_skills: List[str]
    missing_skills: List[str]
    priority_skills: List[str]
    readiness_pct: int
    learning_roadmap: List[RoadmapItemSchema]

    model_config = {"from_attributes": True}
