from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation
from app.models.message import Message, MessageRole
from app.models.user import User
from app.schemas.conversation import ConversationCreate
from app.schemas.message import MessageCreate


async def create_conversation(
    db: AsyncSession, user: User, data: ConversationCreate
) -> Conversation:
    conversation = Conversation(
        user_id=user.id,
        **data.model_dump(exclude_unset=True),
    )
    db.add(conversation)
    await db.flush()
    await db.refresh(conversation)
    return conversation


async def get_conversation(
    db: AsyncSession, user: User, conversation_id: UUID
) -> Conversation:
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user.id,
        )
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return conversation


async def list_conversations(
    db: AsyncSession, user: User, skip: int = 0, limit: int = 20
) -> tuple[list[Conversation], int]:
    count_q = (
        select(func.count())
        .select_from(Conversation)
        .where(Conversation.user_id == user.id)
    )
    total = (await db.execute(count_q)).scalar()

    q = (
        select(Conversation)
        .where(Conversation.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return list(result.scalars().all()), total


async def delete_conversation(
    db: AsyncSession, user: User, conversation_id: UUID
) -> None:
    conversation = await get_conversation(db, user, conversation_id)
    await db.delete(conversation)
    await db.flush()


async def send_message(
    db: AsyncSession,
    user: User,
    conversation_id: UUID,
    data: MessageCreate,
) -> Message:
    # Verify conversation belongs to user
    await get_conversation(db, user, conversation_id)

    message = Message(
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=data.content,
    )
    db.add(message)
    await db.flush()
    await db.refresh(message)
    # Phase 2: After saving user message, trigger Claude AI response here
    return message


async def list_messages(
    db: AsyncSession,
    user: User,
    conversation_id: UUID,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Message], int]:
    # Verify conversation belongs to user
    await get_conversation(db, user, conversation_id)

    count_q = (
        select(func.count())
        .select_from(Message)
        .where(Message.conversation_id == conversation_id)
    )
    total = (await db.execute(count_q)).scalar()

    q = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return list(result.scalars().all()), total
