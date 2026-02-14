from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.viewing import ViewingStatus


class ViewingCreate(BaseModel):
    apartment_id: UUID
    scheduled_at: datetime
    notes: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None


class ViewingUpdate(BaseModel):
    scheduled_at: datetime | None = None
    status: ViewingStatus | None = None
    notes: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None


class ViewingRead(BaseModel):
    id: UUID
    apartment_id: UUID
    user_id: UUID
    scheduled_at: datetime
    status: ViewingStatus
    notes: str | None
    contact_name: str | None
    contact_phone: str | None
    reminder_sent: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
