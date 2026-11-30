import os
import json
import numpy as np
from typing import List, Dict, Any, Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.job import Job
from app.models.job_match import JobMatch
from app.models.resume import Resume, ResumeExtractedData
from app.models.user import User

def _is_valid_key(key: Optional[str]) -> bool:
    if not key:
        return False
    k = key.lower().strip()
    return not (k.startswith("your_") or "placeholder" in k or k == "")


def _embed_texts(texts: List[str]) -> List[np.ndarray]:
    """Return a list of embedding vectors for the given texts.

    Primary provider: Gemini embeddings (model from settings.EMBEDDING_MODEL).
    Fallback: OpenAI embeddings (text-embedding-ada-002).
    Offline/Demo fallback: TF-IDF vectorizer.
    """
    # Try Gemini first
    if _is_valid_key(settings.GEMINI_API_KEY):
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel(settings.EMBEDDING_MODEL)
            embeddings = model.get_embeddings(contents=texts)
            return [np.array(e.embedding, dtype=np.float32) for e in embeddings]
        except Exception as exc:
            print(f"Gemini embedding failed: {exc}, falling back to OpenAI")

    # Fallback to OpenAI
    if _is_valid_key(settings.OPENAI_API_KEY):
        try:
            import openai
            openai.api_key = settings.OPENAI_API_KEY
            resp = openai.embeddings.create(model="text-embedding-ada-002", input=texts)
            return [np.array(d.embedding, dtype=np.float32) for d in resp.data]
        except Exception as exc:
            print(f"OpenAI embedding failed: {exc}, falling back to local vectorizer")

    # Offline/Demo fallback: Simple word-frequency TF-IDF embedding
    from sklearn.feature_extraction.text import TfidfVectorizer
    vectorizer = TfidfVectorizer(max_features=256, stop_words="english")
    try:
        matrix = vectorizer.fit_transform(texts).toarray()
        return [np.array(row, dtype=np.float32) for row in matrix]
    except Exception:
        # Fallback for empty vocabulary
        return [np.ones(10, dtype=np.float32) for _ in texts]


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return cosine similarity between two vectors (0‑1 range)."""
    if a.size == 0 or b.size == 0:
        return 0.0
    a_norm = a / np.linalg.norm(a)
    b_norm = b / np.linalg.norm(b)
    return float(np.clip(np.dot(a_norm, b_norm), 0.0, 1.0))


def _prepare_candidate_text(resume_data: ResumeExtractedData) -> str:
    """Concatenate relevant extracted fields into a single string for embedding."""
    parts = []
    # Technical skills – list of strings
    if getattr(resume_data, 'technical_skills', None):
        parts.append("Skills: " + ", ".join(resume_data.technical_skills))
    # Education – free text (may be JSON)
    if resume_data.education:
        if isinstance(resume_data.education, (list, dict)):
            parts.append("Education: " + json.dumps(resume_data.education))
        else:
            parts.append("Education: " + str(resume_data.education))
    # Experience – free text (may be JSON)
    if resume_data.experience:
        if isinstance(resume_data.experience, (list, dict)):
            parts.append("Experience: " + json.dumps(resume_data.experience))
        else:
            parts.append("Experience: " + str(resume_data.experience))
    # Certifications
    if resume_data.certifications:
        parts.append("Certifications: " + ", ".join(resume_data.certifications))
    return "\n".join(parts)


def _prepare_job_text(job: Job) -> str:
    """Create a textual representation of a job suitable for embedding."""
    parts = []
    if job.title:
        parts.append(job.title)
    if job.description:
        parts.append(job.description)
    if job.required_skills:
        if isinstance(job.required_skills, list):
            parts.append("Skills: " + ", ".join(job.required_skills))
        else:
            parts.append("Skills: " + str(job.required_skills))
    if job.location:
        parts.append(f"Location: {job.location}")
    return "\n".join(parts)


def compute_matches_for_user(user_id: str, db: Session) -> List[Dict[str, Any]]:
    """Compute semantic job matches for the given user.

    Returns a list of dicts ready for API response, sorted by descending similarity.
    Also upserts rows into the ``job_matches`` table respecting the unique constraint.
    """
    # 1️⃣ Retrieve the active or latest *successful* resume for the user
    latest_resume: Optional[Resume] = (
        db.query(Resume)
        .filter(Resume.user_id == user_id, Resume.is_active == True, Resume.parse_status == "success")
        .first()
    )
    if not latest_resume:
        latest_resume = (
            db.query(Resume)
            .filter(Resume.user_id == user_id, Resume.parse_status == "success")
            .order_by(Resume.uploaded_at.desc())
            .first()
        )
    if not latest_resume:
        raise ValueError("No successfully parsed resume found for user")

    # 2️⃣ Load extracted data
    resume_data: ResumeExtractedData = (
        db.query(ResumeExtractedData).filter(ResumeExtractedData.resume_id == latest_resume.id).first()
    )
    if not resume_data:
        raise ValueError("Resume extracted data missing")

    candidate_text = _prepare_candidate_text(resume_data)
    if not candidate_text.strip():
        raise ValueError("Candidate resume contains no extractable text for matching")

    # 3️⃣ Fetch active jobs
    job_query = db.query(Job).filter(Job.is_active == True)  # type: ignore
    jobs = job_query.all()
    if not jobs:
        return []

    job_texts = [_prepare_job_text(job) for job in jobs]

    # Embed candidate and all job texts together so offline TF-IDF uses a shared vocabulary
    all_texts = [candidate_text] + job_texts
    all_embeddings = _embed_texts(all_texts)
    candidate_emb = all_embeddings[0]
    job_embeddings = all_embeddings[1:]

    results = []
    for job, job_emb in zip(jobs, job_embeddings):
        score = _cosine_similarity(candidate_emb, job_emb)
        db_score = round(score, 4)

        # Skill overlap
        job_skills = job.required_skills if isinstance(job.required_skills, list) else []
        resume_skills = resume_data.technical_skills if isinstance(resume_data.technical_skills, list) else []
        
        # Case-insensitive matching
        resume_skills_lower = {s.lower(): s for s in resume_skills}
        matched = []
        missing = []
        for js in job_skills:
            if js.lower() in resume_skills_lower:
                matched.append(js)
            else:
                missing.append(js)

        # Upsert into JobMatch
        existing_match = (
            db.query(JobMatch)
            .filter(
                JobMatch.user_id == user_id,
                JobMatch.resume_id == latest_resume.id,
                JobMatch.job_id == job.id,
            )
            .first()
        )
        if existing_match:
            existing_match.match_score = db_score
            existing_match.matched_skills = matched
            existing_match.missing_skills = missing
            existing_match.embedding_model = settings.EMBEDDING_MODEL or "all-MiniLM-L6-v2"
        else:
            new_match = JobMatch(
                user_id=user_id,
                resume_id=latest_resume.id,
                job_id=job.id,
                match_score=db_score,
                matched_skills=matched,
                missing_skills=missing,
                embedding_model=settings.EMBEDDING_MODEL or "all-MiniLM-L6-v2",
            )
            db.add(new_match)

        results.append(
            {
                "job_id": job.id,
                "title": job.title,
                "company": getattr(job, "company", None),
                "match_score": round(score * 100, 2),
                "matched_skills": matched,
                "missing_skills": missing,
            }
        )
    db.commit()
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results
