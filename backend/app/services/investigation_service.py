from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.investigation import Investigation
from app.models.user import User
from app.schemas.investigation import InvestigationCreate, InvestigationUpdate


async def create_investigation(
    db: AsyncSession, user: User, data: InvestigationCreate
) -> Investigation:
    investigation = Investigation(
        user_id=user.id,
        **data.model_dump(exclude_unset=True),
    )
    db.add(investigation)
    await db.flush()
    await db.refresh(investigation)
    return investigation


async def get_investigation(
    db: AsyncSession, user: User, investigation_id: UUID
) -> Investigation:
    result = await db.execute(
        select(Investigation).where(
            Investigation.id == investigation_id,
            Investigation.user_id == user.id,
        )
    )
    investigation = result.scalar_one_or_none()
    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )
    return investigation


async def list_investigations(
    db: AsyncSession, user: User, skip: int = 0, limit: int = 20
) -> tuple[list[Investigation], int]:
    count_q = (
        select(func.count())
        .select_from(Investigation)
        .where(Investigation.user_id == user.id)
    )
    total = (await db.execute(count_q)).scalar()

    q = (
        select(Investigation)
        .where(Investigation.user_id == user.id)
        .order_by(Investigation.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return list(result.scalars().all()), total


async def update_investigation(
    db: AsyncSession,
    user: User,
    investigation_id: UUID,
    data: InvestigationUpdate,
) -> Investigation:
    investigation = await get_investigation(db, user, investigation_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(investigation, field, value)
    await db.flush()
    await db.refresh(investigation)
    return investigation


async def delete_investigation(
    db: AsyncSession, user: User, investigation_id: UUID
) -> None:
    investigation = await get_investigation(db, user, investigation_id)
    await db.delete(investigation)
    await db.flush()
