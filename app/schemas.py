from datetime import datetime
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TicketCategory(StrEnum):
    BUG = "bug"
    BILLING = "billing"
    FEATURE_REQUEST = "feature_request"
    ACCESS = "access"
    OTHER = "other"


class TicketSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketCreate(BaseModel):
    raw_text: str = Field(..., min_length=10, max_length=10000)
    source: str | None = Field(default=None, max_length=100)


class TriageExtraction(BaseModel):
    category: TicketCategory
    severity: TicketSeverity
    summary: str = Field(..., min_length=5, max_length=300)
    suggested_action: str = Field(..., min_length=5, max_length=500)


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    raw_text: str
    source: str | None
    category: TicketCategory
    severity: TicketSeverity
    summary: str
    suggested_action: str
    classifier_provider: Literal["stub", "gemini"]
    classifier_model: str
    created_at: datetime