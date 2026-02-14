from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.conversation import ConversationType


class ConversationCreate(BaseModel):
    title: str
    conversation_type: ConversationType = ConversationType.GENERAL
    investigation_id: UUID | None = None
    apartment_id: UUID | None = None


class ConversationRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    conversation_type: ConversationType
    investigation_id: UUID | None
    apartment_id: UUID | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
