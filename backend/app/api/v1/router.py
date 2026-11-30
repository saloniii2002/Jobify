from fastapi import APIRouter
from app.api.v1.routers import auth, profile, match, job, resume
from app.api.v1.routers import skill_gap as skill_gap_router, saved_jobs as saved_jobs_router
from app.api.v1.routers import interview as interview_router

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(profile.router, prefix="/profile", tags=["Candidate Profile"])
api_router.include_router(resume.router, prefix="/resume", tags=["Resume Analyzer"])
api_router.include_router(job.router, prefix="/jobs", tags=["Job Discovery"])
api_router.include_router(match.router, prefix="/match", tags=["Job Matching"])
api_router.include_router(skill_gap_router.router, prefix="/skill-gap", tags=["Skill Gap"])
api_router.include_router(saved_jobs_router.router, prefix="/saved-jobs", tags=["Saved Jobs"])
api_router.include_router(interview_router.router, prefix="/interview", tags=["GenAI Interview Studio"])
