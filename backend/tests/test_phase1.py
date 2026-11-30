"""
Phase 1 Integration Tests: Auth and Profile Endpoints
Runs on an isolated SQLite in-memory database using FastAPI TestClient.

IMPORTANT: env vars and engine override must happen BEFORE any app module is
imported, so this file sets them at the top before any relative imports.
"""
import os
import sys

# --- Env setup FIRST (before any app import) ---
os.environ["APP_ENV"] = "test"
os.environ["TESTING"] = "1"
# Provide a SQLite URL so Settings does not build a MySQL URL
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# --- Now import SQLAlchemy plumbing ---
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# --- Import (and immediately override) the database module ---
import app.core.database as db_mod
from app.core.database import Base, get_db

TEST_DB_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Replace engine and session factory BEFORE any router/app is imported
db_mod.engine = test_engine
db_mod.SessionLocal = TestingSessionLocal

# --- Register models and create tables ---
import app.models  # noqa: F401 – registers ORM models on Base
Base.metadata.create_all(bind=test_engine)

# --- Create the FastAPI test app ---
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
import pytest

client = TestClient(fastapi_app)


# ===========================================================================
# Tests
# ===========================================================================

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_user_registration_and_duplicate():
    payload = {
        "email": "phase1_candidate@example.com",
        "password": "SecurePassword123!",
        "full_name": "Phase One Candidate",
    }
    # First registration should succeed
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text
    data = response.json()
    assert "access_token" in data
    assert data["email"] == payload["email"]
    assert data["role"] == "candidate"

    # Duplicate registration should return 409
    dup_response = client.post("/api/v1/auth/register", json=payload)
    assert dup_response.status_code == 409


def test_user_login_success_and_failure():
    # Ensure user exists (may already exist from previous test)
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "logintest@example.com",
            "password": "SecurePassword123!",
            "full_name": "Login Test",
        },
    )

    # Successful login
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "logintest@example.com", "password": "SecurePassword123!"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    # Wrong password should return 401
    bad_response = client.post(
        "/api/v1/auth/login",
        json={"email": "logintest@example.com", "password": "WrongPassword!"},
    )
    assert bad_response.status_code == 401


def test_auth_me_and_profile_flow():
    # Register fresh user
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "profileflow@example.com",
            "password": "SecurePassword123!",
            "full_name": "Profile Flow User",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # GET /auth/me
    me_response = client.get("/api/v1/auth/me", headers=headers)
    assert me_response.status_code == 200, me_response.text
    me_data = me_response.json()
    assert me_data["email"] == "profileflow@example.com"
    assert me_data["full_name"] == "Profile Flow User"

    # GET /profile/ — auto-created on registration
    profile_response = client.get("/api/v1/profile/", headers=headers)
    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["user_id"] == me_data["id"]

    # PUT /profile/ — update
    update_payload = {
        "target_role": "AI / Full-Stack Engineer",
        "experience_level": "entry",
        "preferred_location": "Bangalore / Remote",
        "preferred_job_type": "full-time",
        "skills_summary": "Python, FastAPI, React, PyTorch, MySQL",
        "bio": "Passionate software engineer focused on AI/ML systems",
        "github_url": "https://github.com/profileflow",
    }
    put_response = client.put("/api/v1/profile/", json=update_payload, headers=headers)
    assert put_response.status_code == 200, put_response.text
    updated = put_response.json()
    assert updated["target_role"] == "AI / Full-Stack Engineer"
    assert updated["skills_summary"] == "Python, FastAPI, React, PyTorch, MySQL"

    # Unauthenticated request should fail
    unauth_response = client.get("/api/v1/profile/")
    assert unauth_response.status_code == 401


def test_candidate_data_isolation():
    """User A's data should not be accessible by User B."""
    # Register User A
    reg_a = client.post(
        "/api/v1/auth/register",
        json={"email": "user_a_p1@example.com", "password": "Password123!", "full_name": "User A"},
    )
    assert reg_a.status_code == 201
    token_a = reg_a.json()["access_token"]

    # Register User B
    reg_b = client.post(
        "/api/v1/auth/register",
        json={"email": "user_b_p1@example.com", "password": "Password123!", "full_name": "User B"},
    )
    assert reg_b.status_code == 201
    token_b = reg_b.json()["access_token"]

    # Update User A's profile
    client.put(
        "/api/v1/profile/",
        json={"target_role": "Data Scientist"},
        headers={"Authorization": f"Bearer {token_a}"},
    )

    # User B reads own profile — must NOT see User A's data
    profile_b = client.get(
        "/api/v1/profile/",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert profile_b.status_code == 200
    assert profile_b.json().get("target_role") != "Data Scientist"


if __name__ == "__main__":
    tests = [
        test_health_check,
        test_user_registration_and_duplicate,
        test_user_login_success_and_failure,
        test_auth_me_and_profile_flow,
        test_candidate_data_isolation,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS: {t.__name__}")
            passed += 1
        except Exception as exc:
            print(f"  FAIL: {t.__name__} — {exc}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
