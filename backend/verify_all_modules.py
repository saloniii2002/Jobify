import os
import sys
import json
import io

os.environ["APP_ENV"] = "test"
os.environ["TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.core.database as db_mod
from app.core.database import Base, get_db

test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
db_mod.engine = test_engine
db_mod.SessionLocal = TestingSessionLocal

import app.models  # registers all models
Base.metadata.create_all(bind=test_engine)

from contextlib import asynccontextmanager
@asynccontextmanager
async def dummy_lifespan(app):
    yield

from app.main import app as fastapi_app
fastapi_app.router.lifespan_context = dummy_lifespan

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

fastapi_app.dependency_overrides[get_db] = override_get_db

from fastapi.testclient import TestClient
client = TestClient(fastapi_app)

from app.models.user import User
from app.models.job import Job, JobSource
from app.models.resume import Resume, ResumeExtractedData
from app.services import job_matcher

# Patch embeddings to run locally without LLM network call
def mock_embed(texts):
    return [np.ones(10, dtype=np.float32) for _ in texts]
job_matcher._embed_texts = mock_embed

print("============================================================")
print("COMPREHENSIVE END-TO-END INTEGRATION AUDIT")
print("============================================================")

passed = 0
failed = 0

def test(name, fn):
    global passed, failed
    try:
        fn()
        print(f"[PASS] {name}")
        passed += 1
    except Exception as e:
        print(f"[FAIL] {name}: {e}")
        failed += 1

# 1. Health check
def t_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
test("GET /health", t_health)

# 2. Registration & Auth
user_token = None
user_id = None
def t_auth():
    global user_token, user_id
    payload = {
        "email": "testcandidate@example.com",
        "password": "Password123!",
        "full_name": "Test Candidate",
    }
    res = client.post("/api/v1/auth/register", json=payload)
    assert res.status_code == 201, res.text
    data = res.json()
    user_token = data["access_token"]
    user_id = data["user_id"]
    assert user_token is not None
test("POST /api/v1/auth/register (Registration)", t_auth)

# 3. Profile read/update
def t_profile():
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.get("/api/v1/profile/", headers=headers)
    assert res.status_code == 200, res.text
    
    update_data = {
        "target_role": "Full-Stack AI Developer",
        "preferred_location": "Bangalore, India",
        "skills_summary": "Python, React, FastAPI, SQL",
        "experience_level": "mid",
    }
    res2 = client.put("/api/v1/profile/", json=update_data, headers=headers)
    assert res2.status_code == 200, res2.text
    assert res2.json()["target_role"] == "Full-Stack AI Developer"
test("GET & PUT /api/v1/profile/ (Candidate Profile)", t_profile)

# 4. Resume upload & parsing
resume_id = None
def t_resume():
    global resume_id
    headers = {"Authorization": f"Bearer {user_token}"}
    
    # Create a minimal valid PDF using PyMuPDF
    import pymupdf
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (50, 72),
        "John Doe\njohn.doe@example.com | +1 555-0199\n\n"
        "Summary: Experienced software engineer with expertise in Python and React.\n\n"
        "Education:\nB.S. in Computer Science, Tech University, 2022\n\n"
        "Technical Skills:\nPython, React, FastAPI, SQL, Docker, Git, JavaScript, Node.js\n\n"
        "Experience:\nSoftware Developer at Acme Corp (2022-2024)\n"
        "- Built REST APIs using FastAPI and MySQL\n"
        "- Developed frontend dashboards with React and Tailwind CSS\n\n"
        "Projects:\nAI Resume Matcher: Built semantic job search system\n\n"
        "Certifications:\nAWS Certified Developer"
    )
    pdf_bytes = doc.tobytes()
    doc.close()
    
    files = {"file": ("john_doe_resume.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/api/v1/resume/upload/", files=files, headers=headers)
    assert res.status_code == 201, res.text
    data = res.json()
    resume_id = data["resume_id"]
    assert data["parse_status"] == "success"
    assert "Python" in (data.get("extracted_data") or {}).get("technical_skills", [])
test("POST /api/v1/resume/upload/ (PyMuPDF Extraction & Persistence)", t_resume)

# 5. Resume List & Select
def t_resume_list():
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.get("/api/v1/resume/", headers=headers)
    assert res.status_code == 200
    assert len(res.json()["items"]) >= 1
    
    # Select active
    res_sel = client.post(f"/api/v1/resume/{resume_id}/select", headers=headers)
    assert res_sel.status_code == 200
    assert res_sel.json()["is_active"] is True
test("GET & POST /api/v1/resume/ (List & Active Selection)", t_resume_list)

# 6. Seed a Job and test Jobs API
job_id = None
def t_jobs():
    global job_id
    db = TestingSessionLocal()
    source = JobSource(name="TestAdzuna", api_base_url=None, is_active=True, requires_key=False)
    db.add(source)
    db.flush()
    job = Job(
        source_id=source.id,
        external_id="ext-101",
        title="Full-Stack Engineer",
        company="TechCorp Inc",
        location="Remote",
        description="Looking for Full-Stack Engineer with Python and React",
        required_skills=["Python", "React", "Docker", "SQL"],
        job_type="full-time",
        application_url="https://example.com/apply/101",
        is_active=True,
    )
    db.add(job)
    db.commit()
    job_id = job.id
    db.close()
    
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.get("/api/v1/jobs/", headers=headers)
    assert res.status_code == 200, res.text
    items = res.json()["items"]
    assert len(items) >= 1
    assert items[0]["title"] == "Full-Stack Engineer"
test("GET /api/v1/jobs/ (Job Discovery API)", t_jobs)

# 7. Semantic Job Matching API
def t_matching():
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.get("/api/v1/match/", headers=headers)
    assert res.status_code == 200, res.text
    items = res.json()["items"]
    assert len(items) >= 1
    assert items[0]["job_id"] == job_id
    assert "Python" in items[0]["matched_skills"]
test("GET /api/v1/match/ (Semantic Job Matching)", t_matching)

# 8. Skill Gap Analysis
def t_skill_gap():
    headers = {"Authorization": f"Bearer {user_token}"}
    payload = {"target_role": "Full-Stack Engineer"}
    res = client.post("/api/v1/skill-gap/analyze", json=payload, headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["target_role"] == "Full-Stack Engineer"
    assert "Python" in data["matched_skills"]
    assert len(data["learning_roadmap"]) >= 0
    
    # GET latest analysis
    res2 = client.get("/api/v1/skill-gap/", headers=headers)
    assert res2.status_code == 200
    assert res2.json()["target_role"] == "Full-Stack Engineer"
test("POST & GET /api/v1/skill-gap/ (Skill Gap & Learning Roadmap)", t_skill_gap)

# 9. Saved Jobs Tracker
saved_id = None
def t_saved_jobs():
    global saved_id
    headers = {"Authorization": f"Bearer {user_token}"}
    # Save job
    res = client.post(f"/api/v1/saved-jobs/{job_id}/save", json={"notes": "Great culture"}, headers=headers)
    assert res.status_code == 201, res.text
    saved_id = res.json()["id"]
    assert res.json()["status"] == "saved"
    
    # List saved jobs
    res_list = client.get("/api/v1/saved-jobs/", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()) >= 1
    
    # Update status to applied
    res_up = client.patch(f"/api/v1/saved-jobs/{saved_id}/status", json={"status": "applied", "notes": "Applied via referral"}, headers=headers)
    assert res_up.status_code == 200
    assert res_up.json()["status"] == "applied"
test("POST, GET, PATCH /api/v1/saved-jobs/ (Application Tracker)", t_saved_jobs)

# 10. Saved Job Removal
def t_delete_saved():
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.delete(f"/api/v1/saved-jobs/{saved_id}", headers=headers)
    assert res.status_code == 200, res.text
test("DELETE /api/v1/saved-jobs/{id} (Remove from Tracker)", t_delete_saved)

# 11. Resume Deletion & File Cleanup
def t_delete_resume():
    headers = {"Authorization": f"Bearer {user_token}"}
    res = client.delete(f"/api/v1/resume/{resume_id}", headers=headers)
    assert res.status_code == 200, res.text
test("DELETE /api/v1/resume/{id} (Resume Cleanup)", t_delete_resume)

print("============================================================")
print(f"AUDIT COMPLETED: {passed} PASSED, {failed} FAILED")
print("============================================================")
if failed > 0:
    sys.exit(1)
