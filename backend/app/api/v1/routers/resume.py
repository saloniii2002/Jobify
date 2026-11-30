"""
Resume Upload and Management API Router.
Handles secure PDF file upload, PyMuPDF text extraction, AI analysis,
candidate profile synchronization, and resume lifecycle management.
"""
import os
import re
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    status,
)
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.resume import Resume, ResumeExtractedData
from app.models.candidate_profile import CandidateProfile
from app.schemas.resume import (
    ResumeResponse,
    ResumeUploadResponse,
    ResumeListResponse,
    ResumeExtractedDataResponse,
)
from app.services.pdf_extractor import (
    extract_raw_text,
    PDFExtractionError,
)
from app.services.resume_analyzer import analyze_resume_text

router = APIRouter()


def _ensure_upload_dir() -> str:
    """Ensure upload directory exists and return absolute path."""
    upload_dir = os.path.abspath(settings.RESUME_UPLOAD_DIR)
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir


@router.post("/upload/", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload and parse candidate resume PDF.
    - Validates file type and size limit.
    - Generates unique filename to prevent collisions.
    - Extracts raw text using PyMuPDF.
    - Analyzes structured skills, education, experience via AI/LLM.
    - Enforces candidate-only ownership and links to candidate profile.
    """
    # 1. Validate File Extension & Content-Type
    orig_filename = file.filename or "resume.pdf"
    ext = os.path.splitext(orig_filename)[1].lower()
    if ext != ".pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are supported.",
        )

    # 2. Read content and validate size limit
    content = await file.read()
    file_size_bytes = len(content)

    if file_size_bytes == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes).",
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size_bytes > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_MB}MB.",
        )

    # 3. Secure Unique File Storage
    upload_dir = _ensure_upload_dir()
    clean_base = re.sub(r"[^a-zA-Z0-9_.-]", "_", os.path.splitext(orig_filename)[0])[:40]
    unique_storage_filename = f"{uuid.uuid4().hex}_{clean_base}.pdf"
    stored_file_path = os.path.join(upload_dir, unique_storage_filename)

    with open(stored_file_path, "wb") as f:
        f.write(content)

    # 4. Deactivate previous active resumes for this candidate
    db.query(Resume).filter(
        Resume.user_id == current_user.id,
        Resume.is_active == True,
    ).update({"is_active": False})

    # 5. Create Resume DB record
    resume_record = Resume(
        user_id=current_user.id,
        file_name=orig_filename,
        storage_path=stored_file_path,
        file_size_bytes=file_size_bytes,
        parse_status="pending",
        is_active=True,
    )
    db.add(resume_record)
    db.flush()

    # 6. Extract text with PyMuPDF
    is_scanned = False
    raw_text = ""
    try:
        extraction_res = extract_raw_text(stored_file_path)
        raw_text = extraction_res["raw_text"]
        is_scanned = extraction_res["is_scanned"]
        resume_record.raw_text = raw_text
    except PDFExtractionError as pe:
        resume_record.parse_status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process PDF: {pe}",
        )
    except Exception as ge:
        resume_record.parse_status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error extracting text: {ge}",
        )

    # Handle scanned/empty PDFs without selectable text
    if is_scanned and len(raw_text.strip()) < 30:
        resume_record.parse_status = "failed"
        db.commit()
        return ResumeUploadResponse(
            resume_id=resume_record.id,
            file_name=orig_filename,
            parse_status="failed",
            message="This PDF appears to be a scanned document or image without selectable text. OCR is required for text extraction.",
            is_scanned=True,
            extracted_data=None,
        )

    # 7. AI Analysis (Structured Extraction)
    try:
        analysis = analyze_resume_text(raw_text)

        extracted_data_record = ResumeExtractedData(
            resume_id=resume_record.id,
            technical_skills=analysis.technical_skills,
            soft_skills=analysis.soft_skills,
            education=[e.model_dump() for e in analysis.education],
            experience=[e.model_dump() for e in analysis.experience],
            projects=[p.model_dump() for p in analysis.projects],
            certifications=analysis.certifications,
            improvement_suggestions=analysis.improvement_suggestions,
            extraction_model=analysis.extraction_model,
        )
        db.add(extracted_data_record)

        resume_record.parse_status = "success"
        resume_record.parsed_at = datetime.now(timezone.utc)

        # 8. Sync with Candidate Profile
        profile = (
            db.query(CandidateProfile)
            .filter(CandidateProfile.user_id == current_user.id)
            .first()
        )
        if not profile:
            profile = CandidateProfile(user_id=current_user.id)
            db.add(profile)

        # Populate skills if candidate profile skills are empty
        if not profile.skills_summary and analysis.technical_skills:
            profile.skills_summary = ", ".join(analysis.technical_skills[:15])

        # Populate links if profile values are empty and resume found them
        if analysis.contact_info:
            if not profile.linkedin_url and analysis.contact_info.linkedin_url:
                profile.linkedin_url = analysis.contact_info.linkedin_url
            if not profile.github_url and analysis.contact_info.github_url:
                profile.github_url = analysis.contact_info.github_url
            if not profile.preferred_location and analysis.contact_info.location:
                profile.preferred_location = analysis.contact_info.location

        db.commit()
        db.refresh(resume_record)
        db.refresh(extracted_data_record)

        return ResumeUploadResponse(
            resume_id=resume_record.id,
            file_name=orig_filename,
            parse_status="success",
            message="Resume parsed and analyzed successfully.",
            is_scanned=False,
            extracted_data=ResumeExtractedDataResponse.model_validate(extracted_data_record),
        )

    except Exception as exc:
        db.rollback()
        # Ensure we do not lose raw extracted text even if LLM analysis throws
        resume_record.parse_status = "failed"
        resume_record.raw_text = raw_text
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {exc}",
        )


@router.get("/", response_model=ResumeListResponse)
def list_user_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all resumes uploaded by the authenticated user."""
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )

    items = []
    for r in resumes:
        extracted = None
        if r.extracted_data:
            extracted = ResumeExtractedDataResponse.model_validate(r.extracted_data)
        item = ResumeResponse(
            id=r.id,
            user_id=r.user_id,
            file_name=r.file_name,
            file_size_bytes=r.file_size_bytes,
            parse_status=r.parse_status,
            is_active=r.is_active,
            uploaded_at=r.uploaded_at,
            parsed_at=r.parsed_at,
            extracted_data=extracted,
        )
        items.append(item)

    return ResumeListResponse(items=items, total=len(items))


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume_details(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get detailed parsed resume data.
    Enforces user-level isolation: Returns 404 if resume belongs to another user.
    """
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    extracted = None
    if resume.extracted_data:
        extracted = ResumeExtractedDataResponse.model_validate(resume.extracted_data)

    return ResumeResponse(
        id=resume.id,
        user_id=resume.user_id,
        file_name=resume.file_name,
        file_size_bytes=resume.file_size_bytes,
        parse_status=resume.parse_status,
        is_active=resume.is_active,
        uploaded_at=resume.uploaded_at,
        parsed_at=resume.parsed_at,
        extracted_data=extracted,
    )


@router.delete("/{resume_id}", status_code=status.HTTP_200_OK)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a resume, its extracted data, and the stored physical file.
    Enforces candidate-level data isolation.
    """
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    was_active = resume.is_active
    file_path = resume.storage_path

    # Delete from database (cascades to resume_extracted_data)
    db.delete(resume)
    db.commit()

    # Delete physical file from storage
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass

    # If deleted resume was active, set the most recent remaining resume as active
    if was_active:
        latest = (
            db.query(Resume)
            .filter(Resume.user_id == current_user.id)
            .order_by(Resume.uploaded_at.desc())
            .first()
        )
        if latest:
            latest.is_active = True
            db.commit()

    return {"detail": "Resume deleted successfully", "id": resume_id}


@router.post("/{resume_id}/select", response_model=ResumeResponse)
def select_active_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Set a specific resume as the active resume for job matching and interview preparation.
    """
    target_resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not target_resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    # Set all other user resumes to inactive
    db.query(Resume).filter(
        Resume.user_id == current_user.id,
    ).update({"is_active": False})

    target_resume.is_active = True
    db.commit()
    db.refresh(target_resume)

    extracted = None
    if target_resume.extracted_data:
        extracted = ResumeExtractedDataResponse.model_validate(target_resume.extracted_data)

    return ResumeResponse(
        id=target_resume.id,
        user_id=target_resume.user_id,
        file_name=target_resume.file_name,
        file_size_bytes=target_resume.file_size_bytes,
        parse_status=target_resume.parse_status,
        is_active=target_resume.is_active,
        uploaded_at=target_resume.uploaded_at,
        parsed_at=target_resume.parsed_at,
        extracted_data=extracted,
    )
