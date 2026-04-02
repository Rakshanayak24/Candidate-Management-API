from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from datetime import datetime, timezone
from typing import Optional


class CandidateStatus(str, Enum):
    applied = "applied"
    interview = "interview"
    selected = "selected"
    rejected = "rejected"


class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    skill: str
    status: CandidateStatus = CandidateStatus.applied

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name must not be empty.")
        return v

    @field_validator("skill")
    @classmethod
    def skill_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Skill must not be empty.")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "skill": "Python",
                "status": "applied",
            }
        }
    }


class Candidate(CandidateCreate):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class StatusUpdate(BaseModel):
    status: CandidateStatus

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "interview",
            }
        }
    }
