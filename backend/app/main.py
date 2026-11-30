import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base  # noqa: F401 – ensures Base is importable
from app.api.v1.router import api_router
import app.models  # noqa: F401 — registers all ORM models with Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure upload directory exists
    os.makedirs(settings.RESUME_UPLOAD_DIR, exist_ok=True)
    if not os.environ.get("TESTING"):
        # Verify DB connection on startup (raises RuntimeError if unreachable)
        from app.core.database import verify_db_connection
        try:
            verify_db_connection()
        except RuntimeError as exc:
            print(f"[STARTUP ERROR] {exc}")
            # Allow startup to continue so health endpoint still responds
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Resume & Job Matching System — Candidate Portal API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS — allow Vite dev server, local React app, and production domains (e.g. Vercel)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "version": "1.0.0",
    }
