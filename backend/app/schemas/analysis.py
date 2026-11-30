
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AnalysisCreate(BaseModel):
    resume_id: UUID
    job_id: UUID


class AnalysisResponse(BaseModel):
    id: UUID
    user_id: UUID
    resume_id: UUID
    job_id: UUID
    match_score: int | None = Field(default=None, ge=0, le=100)
    matched_skills: str | None
    missing_skills: str | None
    strengths: str | None
    weaknesses: str | None
    improvement_suggestions: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
