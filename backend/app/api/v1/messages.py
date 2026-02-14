from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.message import MessageCreate, MessageRead
from app.services import conversation_service

router = APIRouter(
    prefix="/conversations/{conversation_id}/messages", tags=["Messages"]
)


@router.post("/", response_model=MessageRead, status_code=status.HTTP_201_CREATED)
async def send_message(
    conversation_id: UUID,
    data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message in a conversation."""
    return await conversation_service.send_message(
        db, current_user, conversation_id, data
    )


@router.get("/", response_model=PaginatedResponse[MessageRead])
async def list_messages(
    conversation_id: UUID,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List messages in a conversation."""
    items, total = await conversation_service.list_messages(
        db, current_user, conversation_id, skip, limit
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)
