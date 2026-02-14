from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.message import MessageRole


class MessageCreate(BaseModel):
    content: str


class MessageRead(BaseModel):
    id: UUID
    conversation_id: UUID
    role: MessageRole
    content: str
    token_count: int | None
    created_at: datetime

    model_config = {"from_attributes": True}
