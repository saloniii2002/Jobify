"""
AI Resume Analysis Service.
Uses Gemini as primary LLM and OpenAI as fallback to extract validated structured
resume data into Pydantic models. Falls back to heuristic extraction if LLM is unavailable.
"""
import json
import logging
from typing import Dict, Any, Optional

from app.core.config import settings
from app.schemas.resume import (
    StructuredResumeAnalysis,
    ContactInfo,
    EducationItem,
    ExperienceItem,
    ProjectItem,
)
from app.services.pdf_extractor import (
    extract_contact_info,
    extract_skills_heuristic,
    extract_sections_heuristic,
    generate_ats_suggestions,
)

logger = logging.getLogger(__name__)


def _is_valid_key(key: Optional[str]) -> bool:
    if not key:
        return False
    k = key.lower().strip()
    return not (k.startswith("your_") or "placeholder" in k or k == "")


SYSTEM_PROMPT = """
You are an expert ATS (Applicant Tracking System) and AI Resume Parser.
Analyze the following resume text and extract the candidate's information into a strict JSON object.
Do NOT invent information that is absent from the resume.

Return ONLY a JSON object with this exact structure:
{
    "candidate_summary": "1-3 sentence professional summary",
    "contact_info": {
        "full_name": "Full Name or null",
        "email": "Email address or null",
        "phone": "Phone number or null",
        "location": "City, State, or Country or null",
        "linkedin_url": "LinkedIn URL or null",
        "github_url": "GitHub URL or null",
        "portfolio_url": "Portfolio URL or null"
    },
    "technical_skills": ["List of all individual technical skills and tools"],
    "skills_by_category": {
        "Languages": ["Python", "JavaScript", ...],
        "Frameworks & Libraries": ["FastAPI", "React", ...],
        "Databases": ["MySQL", "Redis", ...],
        "Tools & Platforms": ["Docker", "Git", "AWS", ...]
    },
    "soft_skills": ["Communication", "Problem Solving", ...],
    "education": [
        {
            "institution": "University/College name",
            "degree": "Degree name (e.g. B.Tech)",
            "field_of_study": "Field (e.g. Computer Science)",
            "start_date": "Start date or null",
            "end_date": "End date or Graduation year or null",
            "grade_or_gpa": "GPA/Percentage or null"
        }
    ],
    "experience": [
        {
            "company": "Company Name",
            "title": "Job Title",
            "location": "Location or null",
            "start_date": "Start date or null",
            "end_date": "End date or Present or null",
            "is_current": false,
            "description": "Short summary",
            "highlights": ["Bullet point 1", "Bullet point 2"]
        }
    ],
    "internships": [],
    "projects": [
        {
            "name": "Project Name",
            "description": "Project overview",
            "technologies": ["Tech 1", "Tech 2"],
            "link": "Project link or null"
        }
    ],
    "certifications": ["Certification name 1", "Certification name 2"],
    "improvement_suggestions": [
        "Actionable tip 1 to optimize for ATS",
        "Actionable tip 2",
        "Actionable tip 3"
    ]
}
"""


def _extract_with_gemini(raw_text: str) -> Optional[Dict[str, Any]]:
    """Attempt extraction using Google Gemini model."""
    if not _is_valid_key(settings.GEMINI_API_KEY):
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"{SYSTEM_PROMPT}\n\nRESUME TEXT:\n{raw_text[:12000]}"
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean potential markdown fences ```json ... ```
        if text.startswith("```"):
            lines = text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()

        return json.loads(text)
    except Exception as exc:
        logger.warning("Gemini resume analysis failed: %s", exc)
        return None


def _extract_with_openai(raw_text: str) -> Optional[Dict[str, Any]]:
    """Attempt fallback extraction using OpenAI API."""
    if not _is_valid_key(settings.OPENAI_API_KEY):
        return None

    try:
        import openai
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"RESUME TEXT:\n{raw_text[:12000]}"},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = response.choices[0].message.content
        if content:
            return json.loads(content)
        return None
    except Exception as exc:
        logger.warning("OpenAI resume analysis failed: %s", exc)
        return None


def _extract_with_heuristic(raw_text: str) -> Dict[str, Any]:
    """Reliable heuristic fallback when no LLM key is configured or API calls fail."""
    contact = extract_contact_info(raw_text)
    skills = extract_skills_heuristic(raw_text)
    sections = extract_sections_heuristic(raw_text)
    suggestions = generate_ats_suggestions(raw_text, skills["technical_skills"])

    name = contact.get("full_name") or "Candidate"
    summary = f"{name} is a software and technology candidate with experience in {', '.join(skills['technical_skills'][:5]) if skills['technical_skills'] else 'software engineering'}."

    return {
        "candidate_summary": summary,
        "contact_info": contact,
        "technical_skills": skills["technical_skills"],
        "skills_by_category": skills["skills_by_category"],
        "soft_skills": skills["soft_skills"],
        "education": sections["education"],
        "experience": sections["experience"],
        "internships": [],
        "projects": sections["projects"],
        "certifications": sections["certifications"],
        "improvement_suggestions": suggestions,
    }


def analyze_resume_text(raw_text: str) -> StructuredResumeAnalysis:
    """
    Orchestrate resume analysis:
    1. Try Gemini primary LLM.
    2. Try OpenAI fallback LLM.
    3. Fall back to heuristic rule-based extractor.
    4. Validate and sanitize into StructuredResumeAnalysis Pydantic model.
    """
    model_used = "heuristic-nlp"
    data = None

    # 1. Primary: Gemini
    if settings.LLM_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
        data = _extract_with_gemini(raw_text)
        if data:
            model_used = "gemini-1.5-flash"

    # 2. Fallback: OpenAI
    if not data and settings.OPENAI_API_KEY:
        data = _extract_with_openai(raw_text)
        if data:
            model_used = "openai-gpt-4o-mini"

    # 3. Fallback: Heuristic extraction
    if not data:
        data = _extract_with_heuristic(raw_text)
        model_used = "heuristic-nlp"

    # Merge heuristic contact details if LLM missed them
    heuristic_contact = extract_contact_info(raw_text)
    if "contact_info" in data and isinstance(data["contact_info"], dict):
        for k, v in heuristic_contact.items():
            if not data["contact_info"].get(k) and v:
                data["contact_info"][k] = v
    else:
        data["contact_info"] = heuristic_contact

    # Ensure technical_skills is a list
    if "technical_skills" not in data or not isinstance(data["technical_skills"], list):
        data["technical_skills"] = extract_skills_heuristic(raw_text)["technical_skills"]

    # Ensure improvement suggestions exist
    if not data.get("improvement_suggestions"):
        data["improvement_suggestions"] = generate_ats_suggestions(raw_text, data["technical_skills"])

    data["extraction_model"] = model_used

    # Validate with Pydantic
    try:
        return StructuredResumeAnalysis.model_validate(data)
    except Exception as e:
        logger.warning("Pydantic validation failed for LLM output (%s), using safe heuristic: %s", model_used, e)
        fallback_data = _extract_with_heuristic(raw_text)
        fallback_data["extraction_model"] = f"{model_used}-fallback"
        return StructuredResumeAnalysis.model_validate(fallback_data)
