
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class JobCreate(BaseModel):
    job_title: str
    company_name: str | None = None
    job_description: str
    required_skills: str | None = None


class JobResponse(BaseModel):
    id: UUID
    user_id: UUID
    job_title: str
    company_name: str | None
    job_description: str
    required_skills: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
