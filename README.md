# 🤖 JOBIFY — AI Resume & Job Matching System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?logo=vite)](https://vitejs.dev)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC?logo=tailwind-css)](https://tailwindcss.com)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql)](https://mysql.com)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> **B.Tech Major Project** — An end-to-end AI-powered career platform providing resume parsing, intelligent job discovery, semantic candidate-job matching, skill-gap analysis, personalized learning roadmaps, and an interactive GenAI Interview Studio.

---

## 📑 Table of Contents

- [Features](#-features)
- [Architecture & Tech Stack](#-architecture--tech-stack)
- [Project Directory Structure](#-project-directory-structure)
- [Prerequisites](#-prerequisites)
- [Local Development Setup](#-local-development-setup)
- [Docker Deployment](#-docker-deployment)
- [Database Migrations (Alembic)](#-database-migrations-alembic)
- [Running Backend Tests](#-running-backend-tests)
- [API Documentation](#-api-documentation)
- [Environment Variables Reference](#-environment-variables-reference)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Features

- 📄 **Resume Upload & AI Parsing**: Secure PDF upload, size/type validation, PyMuPDF extraction, and structured Pydantic skill profiling.
- 🎯 **Semantic Job Matching**: Multi-factor scoring (Cosine similarity embeddings + heuristic skill overlap) between candidate profiles and job listings.
- 🔍 **Live Job Discovery**: Automatic background synchronization with external job providers (Adzuna, Remotive).
- 📊 **Skill Gap Analysis**: Compares candidate skills with target roles, calculating a readiness percentage and missing competencies.
- 🗺️ **Personalized Learning Roadmaps**: Actionable milestone-based roadmap with curated resources to close identified skill gaps.
- 💼 **Application Tracker**: Kanban-style status workflow (`saved` → `applied` → `interviewing` → `offered` → `rejected`).
- 🎙️ **GenAI Interview Preparation Studio**:
  - AI-driven question generation customized by target role, experience level, and candidate resume.
  - Gemini 1.5 Flash primary LLM with automatic OpenAI and comprehensive domain heuristic fallback.
  - Real-time answer evaluation, multi-dimensional scoring (relevance, accuracy, completeness), strengths, weaknesses, and sample answers.
  - Full post-interview performance reports with topic-level analytics and revision recommendations.
- 🔐 **Secure Multi-Tenant Architecture**: Strict per-user JWT authorization; candidate data isolation across all endpoints.

---

## 🛠️ Architecture & Tech Stack

```
   ┌─────────────────────────────────────────────────────────┐
   │                    React 18 + Vite SPA                  │
   │               (Tailwind CSS, Zustand, Axios)            │
   └───────────────────────────┬─────────────────────────────┘
                               │ HTTP / REST (JWT)
                               ▼
   ┌─────────────────────────────────────────────────────────┐
   │                    FastAPI Backend                      │
   │      - Router (Auth, Resume, Match, Interview, Jobs)    │
   │      - PyMuPDF text parser                              │
   │      - AI Engine: Gemini 1.5 Flash / OpenAI / Heuristic │
   └───────────────────────────┬─────────────────────────────┘
                               │ SQLAlchemy 2.0 ORM / Alembic
                               ▼
   ┌─────────────────────────────────────────────────────────┐
   │                     MySQL 8.0                           │
   │     Users, Profiles, Resumes, Jobs, Matches, Interviews │
   └─────────────────────────────────────────────────────────┘
```

| Layer | Technologies |
|-------|--------------|
| **Frontend** | React 18, Vite, Tailwind CSS, Lucide Icons, Axios, Zustand |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, SQLAlchemy 2.0, Alembic, Pydantic v2 |
| **Database** | MySQL 8.0 (InnoDB, utf8mb4) |
| **PDF Processing** | PyMuPDF (fitz) |
| **AI / NLP** | Google Gemini 1.5 Flash (`google-generativeai`), OpenAI API, Sentence-Transformers |
| **Authentication** | OAuth2 Bearer JWT (`python-jose`), Passlib with Bcrypt |
| **Production Server** | Nginx (Frontend reverse proxy & static host), Gunicorn/Uvicorn |
| **Containers** | Docker, Docker Compose |

---

## 📁 Project Directory Structure

```
ai-resume-job-matcher/
├── docker-compose.yml              # Production multi-container orchestration
├── .env.example                    # Global environment template
├── README.md                       # Complete project documentation
├── backend/
│   ├── alembic/                    # Database migration environment
│   │   ├── versions/               # Versioned migration scripts
│   │   └── env.py                  # Migration runtime configuration
│   ├── alembic.ini                 # Alembic configuration file
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── router.py           # Master API v1 router
│   │   │   └── routers/            # Feature routers: auth, resume, match, interview, etc.
│   │   ├── core/
│   │   │   ├── config.py           # Pydantic BaseSettings management
│   │   │   ├── database.py         # Lazy engine initialization & session factory
│   │   │   ├── deps.py             # Auth & DB dependency injectors
│   │   │   └── security.py         # JWT tokens & Bcrypt hashing
│   │   ├── models/                 # SQLAlchemy Declarative ORM models
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   ├── services/               # Core business logic: parser, matcher, interview studio
│   │   └── main.py                 # FastAPI application entrypoint
│   ├── tests/                      # Automated test suite (20 tests covering all modules)
│   │   ├── test_phase1.py          # Auth, Profile & Data Isolation tests
│   │   ├── test_phase2.py          # Resume upload, PyMuPDF, OCR detection tests
│   │   └── test_phase3_interview.py# GenAI Interview Studio, questions & scoring tests
│   ├── Dockerfile                  # Production container definition for FastAPI
│   ├── requirements.txt            # Python dependencies
│   └── .env.example                # Backend environment template
└── frontend/
    ├── src/
    │   ├── components/             # Reusable UI components (StatCard, Toast, Layout)
    │   ├── pages/                  # Route views (Dashboard, Resume, InterviewPrep, Jobs)
    │   ├── services/api.js         # Centralized Axios client with JWT interceptor
    │   ├── store/authStore.js      # Zustand authentication state
    │   ├── App.jsx                 # Client router configuration
    │   └── main.jsx                # React root mount
    ├── Dockerfile                  # Multi-stage container build with Nginx
    ├── nginx.conf                  # Production reverse proxy config
    ├── package.json                # Node.js dependencies & build scripts
    └── vite.config.js              # Vite build setup
```

---

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: 18.x or 20.x LTS with npm
- **MySQL Server**: 8.0 (or Docker)
- **Docker & Docker Compose** (optional, recommended for production)

---

## 🚀 Local Development Setup

### 1. Database Setup
Ensure MySQL 8.0 is running locally and create the database:
```sql
CREATE DATABASE ai_resume_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# Install dependencies:
pip install -r requirements.txt

# Create your local .env file:
copy .env.example .env

# Run database migrations:
alembic upgrade head

# Start development API server:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Backend API will be available at **`http://localhost:8000`**.  
Interactive Swagger docs: **`http://localhost:8000/docs`**.

### 3. Frontend Setup
In a new terminal:
```bash
cd frontend
npm install
npm run dev
```
Frontend development server will run at **`http://localhost:5173`**.

---

## 🐳 Docker Deployment

The application is fully containerized using a multi-service Docker Compose architecture:
- `db`: MySQL 8.0 with persistent storage volume and automatic healthcheck.
- `backend`: FastAPI running under Uvicorn with PyMuPDF and Python 3.11.
- `frontend`: Production Vite build served by an optimized Nginx web server with API reverse proxying.

```bash
# 1. Prepare environment configuration
copy .env.example .env

# 2. Build and start all services in detached mode
docker compose up --build -d

# 3. Check container health status
docker compose ps

# 4. View backend logs
docker compose logs -f backend
```

Access the application:
- **Web App**: `http://localhost`
- **Backend API**: `http://localhost/api/v1`
- **Interactive API Docs**: `http://localhost:8000/docs`

---

## 🔄 Database Migrations (Alembic)

Alembic manages all schema migrations. Versioned scripts reside in `backend/alembic/versions/`.

```bash
cd backend

# Apply all pending migrations to the latest version:
alembic upgrade head

# Rollback the most recent migration:
alembic downgrade -1

# Generate a new migration after editing SQLAlchemy models:
alembic revision --autogenerate -m "describe_changes"
```

---

## 🧪 Running Backend Tests

The project includes an isolated, comprehensive automated test suite that uses SQLite in-memory databases with mocked external LLMs. **No running MySQL instance or paid API keys are required to execute tests.**

```bash
cd backend
python -m pytest -v tests
```

### Test Suite Summary:
- **`tests/test_phase1.py`**: Healthcheck, candidate registration, duplicate email handling, login validation, JWT access control, candidate profile CRUD, and tenant data isolation.
- **`tests/test_phase2.py`**: Resume PDF upload, PyMuPDF text extraction, non-PDF rejection, empty file handling, scanned document detection, duplicate filename collision safety, and physical file cleanup.
- **`tests/test_phase3_interview.py`**: GenAI Interview Studio session creation, resume-based skill personalization, role-specific question generation, answer submission, multi-metric scoring evaluation, performance report generation, interview history, and candidate isolation.

**Result: 20 Passed / 0 Failed.**

---

## 📖 API Documentation

FastAPI automatically generates interactive OpenAPI documentation:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints:
| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/health` | Service health status | No |
| `POST` | `/api/v1/auth/register` | Register new candidate account | No |
| `POST` | `/api/v1/auth/login` | Login and obtain JWT access token | No |
| `GET` | `/api/v1/auth/me` | Fetch authenticated user information | Yes |
| `GET` | `/api/v1/profile/` | Fetch candidate profile details | Yes |
| `PUT` | `/api/v1/profile/` | Update candidate target role & skills | Yes |
| `POST` | `/api/v1/resume/upload/` | Upload & extract PDF resume | Yes |
| `GET` | `/api/v1/resume/` | List all user's uploaded resumes | Yes |
| `DELETE` | `/api/v1/resume/{id}` | Delete resume and physical file | Yes |
| `GET` | `/api/v1/jobs/` | Search and discover jobs | Yes |
| `POST` | `/api/v1/match/run` | Calculate candidate-to-job matching | Yes |
| `POST` | `/api/v1/skill-gap/analyze` | Run skill gap analysis for target role | Yes |
| `POST` | `/api/v1/interview/sessions` | Create GenAI interview session & questions | Yes |
| `POST` | `/api/v1/interview/sessions/{id}/answers` | Submit question answer for AI evaluation | Yes |
| `POST` | `/api/v1/interview/sessions/{id}/complete`| Finalize interview and generate report | Yes |
| `GET` | `/api/v1/interview/history` | List candidate's past interview sessions | Yes |

---

## ⚙️ Environment Variables Reference

| Variable | Description | Default / Example |
|---|---|---|
| `APP_NAME` | Name displayed in API responses | `JOBIFY` |
| `APP_ENV` | Application environment (`development` / `production` / `test`) | `development` |
| `SECRET_KEY` | Secret key used for signing JWT access tokens | 32+ character random string |
| `DATABASE_URL` | SQLAlchemy connection string | `mysql+pymysql://user:pwd@host:3306/db?charset=utf8mb4` |
| `RESUME_UPLOAD_DIR` | Local disk directory for storing uploaded PDFs | `./uploads/resumes` |
| `MAX_UPLOAD_SIZE_MB`| Maximum allowed PDF upload size in megabytes | `10` |
| `LLM_PROVIDER` | Primary AI provider (`gemini` or `openai`) | `gemini` |
| `GEMINI_API_KEY` | Google Gemini API Key | `AIzaSy...` (optional, falls back gracefully) |
| `OPENAI_API_KEY` | OpenAI API Key | `sk-...` (optional) |
| `ADZUNA_APP_ID` | Adzuna Job API Application ID | Optional |
| `ADZUNA_APP_KEY` | Adzuna Job API Application Key | Optional |

---

## ❓ Troubleshooting

1. **Database connection error on startup:**
   - Verify MySQL is running on port 3306.
   - Check `MYSQL_USER`, `MYSQL_PASSWORD`, and `DATABASE_URL` in `.env`.
   - Run `alembic upgrade head` to ensure all tables exist.

2. **Resume upload fails with 400 Bad Request:**
   - Confirm the file is a valid PDF (`application/pdf`).
   - Check that the file size is under 10MB.
   - Ensure the server has write permissions to `uploads/resumes/`.

3. **Gemini AI question generation falls back to heuristic bank:**
   - Verify `GEMINI_API_KEY` in `.env` is valid and has Gemini API quota.
   - The platform automatically falls back to an extensive built-in question bank and rubric system if the key is missing or invalid.

---

## 📄 License
This project is open-source under the MIT License.
