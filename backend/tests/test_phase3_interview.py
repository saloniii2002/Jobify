"""
Phase 3 Integration Tests: GenAI Interview Preparation Studio
Tests interview session creation, question generation, answer evaluation,
report generation, adaptive difficulty, history, and data isolation.
All LLM calls are mocked — no real API key is required.
"""
import os
import sys
from unittest.mock import patch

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
import pytest

client = TestClient(fastapi_app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _register_and_login(email: str, name: str = "Interview Tester") -> str:
    """Register a user and return a valid JWT access token."""
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Password123!", "full_name": name},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


MOCK_QUESTIONS = [
    {"question_number": 1, "question_text": "Explain Python's GIL.", "category": "Python", "difficulty": "medium"},
    {"question_number": 2, "question_text": "What is dependency injection in FastAPI?", "category": "FastAPI", "difficulty": "medium"},
    {"question_number": 3, "question_text": "How does async/await work in Python?", "category": "Python", "difficulty": "medium"},
    {"question_number": 4, "question_text": "Describe RESTful API design principles.", "category": "System Design", "difficulty": "easy"},
    {"question_number": 5, "question_text": "What is the difference between SQL and NoSQL?", "category": "Database", "difficulty": "easy"},
]

MOCK_EVALUATION = {
    "relevance_score": 0.85,
    "accuracy_score": 0.80,
    "completeness_score": 0.75,
    "covered_concepts": ["GIL", "threading"],
    "missing_concepts": ["asyncio"],
    "strengths": ["Clear explanation"],
    "weaknesses": ["Missed async context"],
    "suggestions": "Also mention asyncio bypasses the GIL.",
    "sample_answer": "The GIL is a mutex that protects Python objects...",
    "follow_up_questions": ["How does asyncio differ from threading?"],
}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_interview_session_creation():
    """POST /interview/sessions creates a session and returns questions."""
    token = _register_and_login("interview_basic@example.com")
    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=MOCK_QUESTIONS,
    ):
        resp = client.post(
            "/api/v1/interview/sessions",
            json={
                "target_role": "Python Backend Developer",
                "experience_level": "junior",
                "interview_type": "technical",
                "difficulty": "medium",
                "total_questions": 5,
            },
            headers=_auth(token),
        )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert "id" in data
    assert len(data["questions"]) == 5


def test_session_uses_resume_skills():
    """
    Verify candidate_skills is passed to generate_questions_for_session.
    """
    token = _register_and_login("interview_resume_skills@example.com", "Resume Skill User")
    captured: list = []

    def capture_call(**kwargs):
        captured.append(kwargs.get("candidate_skills", []))
        return MOCK_QUESTIONS

    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        side_effect=capture_call,
    ):
        resp = client.post(
            "/api/v1/interview/sessions",
            json={
                "target_role": "ML Engineer",
                "experience_level": "mid",
                "interview_type": "technical",
                "difficulty": "medium",
                "total_questions": 5,
            },
            headers=_auth(token),
        )
    assert resp.status_code == 201, resp.text
    assert len(captured) > 0
    assert isinstance(captured[0], list)


def test_target_role_personalisation():
    """Different target roles produce distinct question sets via heuristic or mocked LLM."""
    token = _register_and_login("interview_roles@example.com", "Role Personalise")

    questions_ml = [
        {"question_number": 1, "question_text": "Explain bias-variance tradeoff.", "category": "ML", "difficulty": "medium"},
    ]
    questions_be = [
        {"question_number": 1, "question_text": "What is REST?", "category": "API Design", "difficulty": "easy"},
    ]

    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=questions_ml,
    ):
        resp_ml = client.post(
            "/api/v1/interview/sessions",
            json={"target_role": "ML Engineer", "experience_level": "junior",
                  "interview_type": "technical", "difficulty": "medium", "total_questions": 1},
            headers=_auth(token),
        )
    assert resp_ml.status_code == 201
    assert "bias" in resp_ml.json()["questions"][0]["question_text"].lower()

    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=questions_be,
    ):
        resp_be = client.post(
            "/api/v1/interview/sessions",
            json={"target_role": "Backend Developer", "experience_level": "junior",
                  "interview_type": "technical", "difficulty": "medium", "total_questions": 1},
            headers=_auth(token),
        )
    assert resp_be.status_code == 201
    assert "rest" in resp_be.json()["questions"][0]["question_text"].lower()


def test_answer_submission_and_evaluation():
    """Submit an answer to a question and verify evaluation is returned."""
    token = _register_and_login("interview_eval@example.com", "Eval User")
    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=MOCK_QUESTIONS,
    ):
        session_resp = client.post(
            "/api/v1/interview/sessions",
            json={
                "target_role": "Python Developer",
                "experience_level": "junior",
                "interview_type": "technical",
                "difficulty": "medium",
                "total_questions": 5,
            },
            headers=_auth(token),
        )
    assert session_resp.status_code == 201
    session_id = session_resp.json()["id"]
    question_id = session_resp.json()["questions"][0]["id"]

    with patch(
        "app.api.v1.routers.interview.evaluate_candidate_answer",
        return_value=MOCK_EVALUATION,
    ):
        answer_resp = client.post(
            f"/api/v1/interview/sessions/{session_id}/answers",
            json={"question_id": question_id, "answer_text": "The GIL ensures thread safety in CPython."},
            headers=_auth(token),
        )
    assert answer_resp.status_code == 201, answer_resp.text
    eval_data = answer_resp.json()
    assert eval_data["relevance_score"] == pytest.approx(0.85, abs=0.01)
    assert "strengths" in eval_data


def test_interview_report_generation():
    """Completing all answers and calling finish triggers report generation."""
    token = _register_and_login("interview_report@example.com", "Report User")
    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=MOCK_QUESTIONS[:2],
    ):
        session_resp = client.post(
            "/api/v1/interview/sessions",
            json={
                "target_role": "Backend Developer",
                "experience_level": "junior",
                "interview_type": "technical",
                "difficulty": "medium",
                "total_questions": 2,
            },
            headers=_auth(token),
        )
    assert session_resp.status_code == 201
    session_id = session_resp.json()["id"]
    questions = session_resp.json()["questions"]

    # Submit answers
    with patch(
        "app.api.v1.routers.interview.evaluate_candidate_answer",
        return_value=MOCK_EVALUATION,
    ):
        for q in questions:
            r = client.post(
                f"/api/v1/interview/sessions/{session_id}/answers",
                json={"question_id": q["id"], "answer_text": "Detailed test answer here."},
                headers=_auth(token),
            )
            assert r.status_code == 201, r.text

    # Finish session
    finish = client.post(
        f"/api/v1/interview/sessions/{session_id}/complete",
        headers=_auth(token),
    )
    assert finish.status_code in (200, 201), finish.text

    # Get report
    report_resp = client.get(
        f"/api/v1/interview/sessions/{session_id}/report",
        headers=_auth(token),
    )
    assert report_resp.status_code == 200, report_resp.text
    report = report_resp.json()
    assert "overall_score" in report


def test_interview_history():
    """GET /interview/history returns past interview sessions for user."""
    token = _register_and_login("interview_history@example.com", "History User")
    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=MOCK_QUESTIONS[:1],
    ):
        for i in range(2):
            client.post(
                "/api/v1/interview/sessions",
                json={
                    "target_role": f"Engineer {i}",
                    "experience_level": "junior",
                    "interview_type": "technical",
                    "difficulty": "easy",
                    "total_questions": 1,
                },
                headers=_auth(token),
            )

    history_resp = client.get("/api/v1/interview/history", headers=_auth(token))
    assert history_resp.status_code == 200, history_resp.text
    sessions = history_resp.json()
    assert len(sessions) >= 2


def test_interview_data_isolation():
    """User B must not access User A's interview session."""
    token_a = _register_and_login("interview_iso_a@example.com", "ISO A")
    token_b = _register_and_login("interview_iso_b@example.com", "ISO B")

    with patch(
        "app.api.v1.routers.interview.generate_questions_for_session",
        return_value=MOCK_QUESTIONS[:1],
    ):
        sess = client.post(
            "/api/v1/interview/sessions",
            json={
                "target_role": "Engineer",
                "experience_level": "junior",
                "interview_type": "technical",
                "difficulty": "easy",
                "total_questions": 1,
            },
            headers=_auth(token_a),
        )
    assert sess.status_code == 201
    session_id = sess.json()["id"]

    # User B tries to access User A's session
    r = client.get(f"/api/v1/interview/sessions/{session_id}", headers=_auth(token_b))
    assert r.status_code in (403, 404)


def test_llm_fallback_heuristic():
    """When LLM provider keys are absent, fallback returns valid questions from heuristic bank."""
    from app.services.interview_service import generate_questions_for_session

    with patch("app.services.interview_service.settings") as mock_settings:
        mock_settings.GEMINI_API_KEY = None
        mock_settings.OPENAI_API_KEY = None
        mock_settings.LLM_PROVIDER = "gemini"
        questions = generate_questions_for_session(
            target_role="Python Developer",
            interview_type="technical",
            difficulty="medium",
            total_questions=3,
            candidate_skills=["Python", "FastAPI"],
        )
    assert len(questions) == 3
    assert all("question_text" in q for q in questions)
    assert all("question_number" in q for q in questions)
