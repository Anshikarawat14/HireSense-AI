
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from the .env file")

# Create database engine
engine = create_engine(     #Connects Python to Supabase PostgreSQL
    DATABASE_URL,
    pool_pre_ping=True,
)

# Create database sessions
SessionLocal = sessionmaker(        #Creates individual database sessions
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for database models
Base = declarative_base()           #Parent class for all SQLAlchemy models


# Dependency for FastAPI routes
def get_db():           #Provides a database session to API routes and closes it afterward
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
