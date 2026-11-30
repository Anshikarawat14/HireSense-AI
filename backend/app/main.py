
import logging
from fastapi import HTTPException
from sqlalchemy import text
from app.database import engine
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.resume import router as resume_router
from app.routes.user import router as user_router
from app.routes.job import router as job_router

app = FastAPI(
    title="HireSense AI API",
    description="AI-powered Resume Analyzer and Job Matching Platform",
    version="1.0.0"
)

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://hire-sense-ai-phi.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)
app.include_router(job_router)
app.include_router(resume_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to HireSense AI Backend!"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "HireSense AI",
        "backend": "FastAPI"
    }



@app.get("/api/db-health")
def database_health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "Supabase PostgreSQL"
        }

    except Exception:
        logging.exception("Database connection failed")
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check backend configuration."
        )

