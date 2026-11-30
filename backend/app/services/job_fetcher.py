import os
import json
import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

import httpx
from httpx import Response, TimeoutException, HTTPStatusError

from app.models.job import Job, JobSource
from app.core.database import SessionLocal
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

# Environment variable names (add to .env as needed)
_ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
_ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
_REMOTIVE_API_URL = os.getenv("REMOTIVE_API_URL", "https://remotive.com/api/remote-jobs")

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _handle_http_error(exc: Exception, source_name: str) -> None:
    """Log and re‑raise a generic error for the caller.
    """
    logger.error("%s job fetch error: %s", source_name, exc)
    raise RuntimeError(f"{source_name} fetch failed: {exc}") from exc

# ---------------------------------------------------------------------------
# Normalisation helpers – map raw API fields to our Job model fields
# ---------------------------------------------------------------------------

def _normalize_adzuna_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """Convert an Adzuna job dict to our internal representation.
    Expected fields from Adzuna docs: title, description, location, salary_min,
    salary_max, created, redirect_url, company, category, contract_time,
    contract_type, latitude, longitude, etc.
    """
    # Skills extraction – Adzuna does not provide a dedicated list, we attempt a naive split
    description = item.get("description", "") or ""
    # simple heuristic: look for "Skills:" line and split by commas
    skill_line = None
    for line in description.splitlines():
        if "skill" in line.lower():
            skill_line = line
            break
    skills: List[str] = []
    if skill_line:
        # e.g. "Skills: Python, Docker, AWS"
        parts = skill_line.split(":", 1)[-1]
        skills = [s.strip() for s in parts.split(",") if s.strip()]
    # Salary range – combine min/max if both present
    salary = None
    if item.get("salary_min") and item.get("salary_max"):
        salary = f"${item['salary_min']}-${item['salary_max']}"
    elif item.get("salary_min"):
        salary = f"${item['salary_min']}+"
    elif item.get("salary_max"):
        salary = f"${item['salary_max']}"
    # Experience – not explicit; leave None
    return {
        "external_id": str(item.get("id")),
        "title": item.get("title"),
        "company": item.get("company", {}).get("display_name"),
        "location": item.get("location", {}).get("display_name"),
        "description": description,
        "required_skills": skills or None,
        "experience_required": None,
        "job_type": item.get("contract_type"),
        "salary_range": salary,
        "posted_date": datetime.utcfromtimestamp(item.get("created", 0)).date() if item.get("created") else None,
        "application_url": item.get("redirect_url"),
    }


def _normalize_remotive_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """Convert Remotive job dict to internal representation.
    Remotive fields: id, title, company_name, candidate_required_location,
    description, url, tags (list of skills), publication_date, salary, etc.
    """
    # Tags are a list of skill strings
    skills = item.get("tags") or []
    # Salary – may be a string like "$60k-$80k"
    salary = item.get("salary")
    # Publication date – ISO string
    posted = None
    if item.get("publication_date"):
        try:
            posted = datetime.fromisoformat(item["publication_date"]).date()
        except Exception:
            posted = None
    return {
        "external_id": str(item.get("id")),
        "title": item.get("title"),
        "company": item.get("company_name"),
        "location": item.get("candidate_required_location"),
        "description": item.get("description"),
        "required_skills": skills or None,
        "experience_required": None,
        "job_type": None,
        "salary_range": salary,
        "posted_date": posted,
        "application_url": item.get("url"),
    }

# ---------------------------------------------------------------------------
# Core fetch functions (async)
# ---------------------------------------------------------------------------

async def _fetch_adzuna(session: httpx.AsyncClient, source: JobSource) -> List[Dict[str, Any]]:
    if not (_ADZUNA_APP_ID and _ADZUNA_APP_KEY):
        raise RuntimeError("Adzuna credentials not configured")
    # Simple query: tech jobs in US, 50 results per page, up to 2 pages (example)
    results: List[Dict[str, Any]] = []
    page = 1
    while True:
        params = {
            "app_id": _ADZUNA_APP_ID,
            "app_key": _ADZUNA_APP_KEY,
            "results_per_page": 50,
            "page": page,
            "what": "software developer",
            "where": "United States",
            "content-type": "application/json",
        }
        try:
            resp: Response = await session.get(
                "https://api.adzuna.com/v1/api/jobs/us/search/1",
                params=params,
                timeout=10.0,
            )
            resp.raise_for_status()
        except (TimeoutException, HTTPStatusError) as exc:
            _handle_http_error(exc, "Adzuna")
        data = resp.json()
        items = data.get("results", [])
        if not items:
            break
        for it in items:
            normalized = _normalize_adzuna_item(it)
            results.append(normalized)
        # Adzuna pagination – stop after 2 pages for demo purposes
        if page >= 2:
            break
        page += 1
    return results


async def _fetch_remotive(session: httpx.AsyncClient, source: JobSource) -> List[Dict[str, Any]]:
    try:
        resp = await session.get(_REMOTIVE_API_URL, timeout=10.0)
        resp.raise_for_status()
    except (TimeoutException, HTTPStatusError) as exc:
        _handle_http_error(exc, "Remotive")
    data = resp.json()
    jobs = data.get("jobs", [])
    results = [_normalize_remotive_item(j) for j in jobs]
    return results

# ---------------------------------------------------------------------------
# Public API – sync all sources
# ---------------------------------------------------------------------------

async def sync_all_sources(db: Session) -> Dict[str, Any]:
    """Synchronise jobs from every active JobSource.
    Returns a summary dict with counts per source.
    """
    sources: List[JobSource] = db.query(JobSource).filter(JobSource.is_active == True).all()  # noqa: E712
    summary: Dict[str, Any] = {}
    async with httpx.AsyncClient() as client:
        for source in sources:
            try:
                if source.name.lower() == "adzuna":
                    fetched = await _fetch_adzuna(client, source)
                elif source.name.lower() == "remotive":
                    fetched = await _fetch_remotive(client, source)
                else:
                    logger.info("Unknown source %s – skipped", source.name)
                    continue
                # Upsert jobs
                created = 0
                updated = 0
                fetched_ids = set()
                for job_data in fetched:
                    fetched_ids.add(job_data["external_id"])
                    # Try to locate existing job
                    existing = (
                        db.query(Job)
                        .filter(Job.source_id == source.id, Job.external_id == job_data["external_id"])
                        .first()
                    )
                    if existing:
                        # Update mutable fields
                        for key, val in job_data.items():
                            setattr(existing, key, val)
                        existing.is_active = True
                        updated += 1
                    else:
                        new_job = Job(source_id=source.id, **job_data)
                        db.add(new_job)
                        created += 1
                # Deactivate jobs that were not fetched this run
                if fetched_ids:
                    deactivated_q = (
                        db.query(Job)
                        .filter(Job.source_id == source.id, Job.is_active == True)  # noqa: E712
                        .filter(~Job.external_id.in_(list(fetched_ids)))
                    )
                    deactivated = deactivated_q.update({"is_active": False}, synchronize_session=False)
                    logger.info("Deactivated %s stale jobs for source %s", deactivated, source.name)
                # Update source sync timestamp
                source.last_synced_at = datetime.utcnow()
                db.commit()
                summary[source.name] = {"created": created, "updated": updated, "deactivated": deactivated if fetched_ids else 0}
            except Exception as exc:
                db.rollback()
                logger.exception("Sync failed for source %s", source.name)
                summary[source.name] = {"error": str(exc)}
    return summary

# Synchronous wrapper for FastAPI routes
def sync_all_sources_sync() -> Dict[str, Any]:
    db: Session = SessionLocal()
    try:
        result = asyncio.run(sync_all_sources(db))
        return result
    finally:
        db.close()
