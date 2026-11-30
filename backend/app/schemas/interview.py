from typing import List, Optional
from pydantic import BaseModel, Field

class InterviewConfigCreate(BaseModel):
    target_role: str = Field(..., description="Desired job role for the interview")
    company: Optional[str] = Field(None, description="Company name, if any")
    experience_level: str = Field(..., description="Experience level (fresher, junior, mid, senior)")
    interview_type: str = Field(..., description="Type of interview (technical, hr, mixed, etc.)")
    difficulty: str = Field(..., description="Difficulty level (easy, medium, hard, adaptive)")
    total_questions: int = Field(5, ge=1, le=20, description="Number of questions to generate")
    resume_id: Optional[int] = Field(None, description="Associated resume ID")
    job_description: Optional[str] = Field(None, description="Optional job description for context")
    ai_mode: str = Field("real", description="LLM mode: real or demo")

class InterviewSessionResponse(BaseModel):
    id: int
    status: str
    created_at: str
    total_questions: int
    remaining_questions: int

class QuestionResponse(BaseModel):
    id: int
    question_number: int
    question_text: str
    category: Optional[str]
    difficulty: Optional[str]

class AnswerCreate(BaseModel):
    session_id: Optional[int] = None
    question_id: int
    answer_text: str

class EvaluationResponse(BaseModel):
    answer_id: int
    relevance_score: Optional[float]
    accuracy_score: Optional[float]
    completeness_score: Optional[float]
    strengths: Optional[dict]
    weaknesses: Optional[dict]
    suggestions: Optional[str]

class InterviewReportResponse(BaseModel):
    session_id: int
    overall_score: Optional[float]
    category_scores: Optional[dict]
    weak_topics: Optional[dict]
    strengths: Optional[dict]
    revision_plan: Optional[dict]

class DashboardStatsResponse(BaseModel):
    total_completed: int
    avg_overall_score: Optional[float]
    avg_category_scores: Optional[dict]
    recent_sessions: List[InterviewSessionResponse]
    preparation_progress: Optional[float]
