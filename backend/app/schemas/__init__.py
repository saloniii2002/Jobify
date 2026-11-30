"""Schemas package."""
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
)
from app.schemas.profile import ProfileUpdateRequest, ProfileResponse
from app.schemas.job import JobResponse, PaginatedJobsResponse
from app.schemas.resume import (
    ResumeResponse,
    ResumeUploadResponse,
    ResumeListResponse,
    ResumeExtractedDataResponse,
    StructuredResumeAnalysis,
)
from app.schemas.skill_gap import SkillGapRequest, RoadmapItemSchema, SkillGapResponse
from app.schemas.saved_job import SaveJobRequest, UpdateStatusRequest, SavedJobResponse
