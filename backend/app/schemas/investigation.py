from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel

from app.models.investigation import InvestigationStatus


class InvestigationCreate(BaseModel):
    title: str
    description: str | None = None
    search_criteria: dict[str, Any] | None = None
    min_price: int | None = None
    max_price: int | None = None
    min_rooms: float | None = None
    max_rooms: float | None = None
    city: str | None = None


class InvestigationUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: InvestigationStatus | None = None
    search_criteria: dict[str, Any] | None = None
    min_price: int | None = None
    max_price: int | None = None
    min_rooms: float | None = None
    max_rooms: float | None = None
    city: str | None = None


class InvestigationRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    description: str | None
    status: InvestigationStatus
    search_criteria: dict[str, Any] | None
    min_price: int | None
    max_price: int | None
    min_rooms: float | None
    max_rooms: float | None
    city: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
