"""
Phase 2 Integration Tests: Resume Upload & AI Extraction
Runs on an isolated SQLite in-memory database using FastAPI TestClient.
"""
import os
import sys
import io

# --- Env setup FIRST ---
os.environ["APP_ENV"] = "test"
os.environ["TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.core.database as db_mod
from app.core.database import Base, get_db

TEST_DB_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

db_mod.engine = test_engine
db_mod.SessionLocal = TestingSessionLocal

import app.models  # noqa: F401
Base.metadata.create_all(bind=test_engine)

from contextlib import asynccontextmanager

@asynccontextmanager
async def _dummy_lifespan(app):
    yield

from app.main import app as fastapi_app
fastapi_app.router.lifespan_context = _dummy_lifespan

def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

fastapi_app.dependency_overrides[get_db] = _override_get_db

from fastapi.testclient import TestClient
import pymupdf
import pytest

client = TestClient(fastapi_app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_pdf(
    name="Alex Morgan",
    email="alex.morgan@example.com",
    skills="Python, FastAPI, React, Docker, MySQL, PyTorch, Git",
    scanned=False,
) -> bytes:
    """Generate an in-memory PDF using PyMuPDF."""
    doc = pymupdf.open()
    page = doc.new_page()
    if scanned:
        page.insert_text((50, 72), "Scan")  # minimal text — simulates scanned PDF
    else:
        text = f"""{name}
Email: {email}
Phone: (555) 234-5678
LinkedIn: https://linkedin.com/in/alexmorgan

PROFESSIONAL SUMMARY
Full-Stack AI Engineer with 4 years of experience.

TECHNICAL SKILLS
{skills}

EDUCATION
Stanford University
B.Tech in Computer Science, 2018-2022, GPA: 3.8

EXPERIENCE
Senior Software Engineer, CloudScale Tech, 2022-Present
- Built RESTful microservices using FastAPI and MySQL
- Deployed containerised apps with Docker and Kubernetes

PROJECTS
AI Job Matcher Platform: Semantic search engine using PyTorch and FastAPI.

CERTIFICATIONS
AWS Certified Solutions Architect - Associate
"""
        page.insert_text((50, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _auth_headers(email: str, name: str = "Test User") -> dict:
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": name},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_valid_pdf_upload_and_extraction():
    headers = _auth_headers("resume_upload1@example.com", "Resume Upload One")
    pdf_bytes = _make_pdf()
    resp = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("my_resume.pdf", pdf_bytes, "application/pdf")},
        headers=headers,
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["parse_status"] == "success"
    assert "resume_id" in data
    assert data["extracted_data"] is not None
    extracted = data["extracted_data"]
    assert "Python" in extracted["technical_skills"]
    assert len(extracted["improvement_suggestions"]) >= 1


def test_invalid_file_extension_rejected():
    headers = _auth_headers("resume_upload1@example.com")
    resp = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("notes.txt", b"plain text content", "text/plain")},
        headers=headers,
    )
    assert resp.status_code == 400
    assert "PDF" in resp.json()["detail"] or "pdf" in resp.json()["detail"].lower()


def test_empty_pdf_file_rejected():
    headers = _auth_headers("resume_upload1@example.com")
    resp = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("empty.pdf", b"", "application/pdf")},
        headers=headers,
    )
    assert resp.status_code == 400
    assert "empty" in resp.json()["detail"].lower()


def test_scanned_pdf_detection():
    headers = _auth_headers("scantest@example.com", "Scan Tester")
    scanned = _make_pdf(scanned=True)
    resp = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("scanned_doc.pdf", scanned, "application/pdf")},
        headers=headers,
    )
    # Should succeed but flag as scanned
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["is_scanned"] is True


def test_duplicate_filename_handled_safely():
    headers = _auth_headers("dupfile@example.com", "Dup File User")
    pdf = _make_pdf()
    r1 = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("resume_v1.pdf", pdf, "application/pdf")},
        headers=headers,
    )
    r2 = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("resume_v1.pdf", pdf, "application/pdf")},
        headers=headers,
    )
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["resume_id"] != r2.json()["resume_id"]


def test_tenant_data_isolation():
    """User B must not be able to access or delete User A's resume."""
    headers_a = _auth_headers("iso_user_a@example.com", "ISO User A")
    headers_b = _auth_headers("iso_user_b@example.com", "ISO User B")

    # User A uploads a resume
    r = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("a_resume.pdf", _make_pdf(), "application/pdf")},
        headers=headers_a,
    )
    assert r.status_code == 201
    resume_id = r.json()["resume_id"]

    # User B tries to access it — must get 403 or 404
    get_resp = client.get(f"/api/v1/resume/{resume_id}", headers=headers_b)
    assert get_resp.status_code in (403, 404)

    # User B tries to delete it — must get 403 or 404
    del_resp = client.delete(f"/api/v1/resume/{resume_id}", headers=headers_b)
    assert del_resp.status_code in (403, 404)


def test_resume_list_and_delete():
    headers = _auth_headers("listanddelete@example.com", "List Delete User")
    pdf = _make_pdf()

    # Upload
    upload = client.post(
        "/api/v1/resume/upload/",
        files={"file": ("myresume.pdf", pdf, "application/pdf")},
        headers=headers,
    )
    assert upload.status_code == 201
    resume_id = upload.json()["resume_id"]

    # List
    list_resp = client.get("/api/v1/resume/", headers=headers)
    assert list_resp.status_code == 200
    ids = [r["id"] for r in list_resp.json()["items"]]
    assert resume_id in ids

    # Delete
    del_resp = client.delete(f"/api/v1/resume/{resume_id}", headers=headers)
    assert del_resp.status_code in (200, 204)

    # Confirm gone
    after = client.get("/api/v1/resume/", headers=headers)
    ids_after = [r["id"] for r in after.json()["items"]]
    assert resume_id not in ids_after
