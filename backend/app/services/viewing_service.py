from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.apartment import Apartment
from app.models.investigation import Investigation
from app.models.user import User
from app.models.viewing import Viewing, ViewingStatus
from app.schemas.viewing import ViewingCreate, ViewingUpdate


async def create_viewing(
    db: AsyncSession, user: User, data: ViewingCreate
) -> Viewing:
    # Verify user owns the apartment's investigation
    result = await db.execute(
        select(Apartment)
        .join(Investigation)
        .where(
            Apartment.id == data.apartment_id,
            Investigation.user_id == user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartment not found",
        )
    viewing = Viewing(
        user_id=user.id,
        **data.model_dump(exclude_unset=True),
    )
    db.add(viewing)
    await db.flush()
    await db.refresh(viewing)
    return viewing


async def get_viewing(
    db: AsyncSession, user: User, viewing_id: UUID
) -> Viewing:
    result = await db.execute(
        select(Viewing).where(
            Viewing.id == viewing_id,
            Viewing.user_id == user.id,
        )
    )
    viewing = result.scalar_one_or_none()
    if not viewing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Viewing not found",
        )
    return viewing


async def list_viewings(
    db: AsyncSession,
    user: User,
    skip: int = 0,
    limit: int = 20,
    viewing_status: ViewingStatus | None = None,
    upcoming_only: bool = False,
) -> tuple[list[Viewing], int]:
    base = select(Viewing).where(Viewing.user_id == user.id)
    count_base = (
        select(func.count())
        .select_from(Viewing)
        .where(Viewing.user_id == user.id)
    )

    if viewing_status:
        base = base.where(Viewing.status == viewing_status)
        count_base = count_base.where(Viewing.status == viewing_status)
    if upcoming_only:
        now = datetime.now(timezone.utc)
        base = base.where(Viewing.scheduled_at > now)
        count_base = count_base.where(Viewing.scheduled_at > now)

    total = (await db.execute(count_base)).scalar()
    q = base.order_by(Viewing.scheduled_at.asc()).offset(skip).limit(limit)
    result = await db.execute(q)
    return list(result.scalars().all()), total


async def update_viewing(
    db: AsyncSession,
    user: User,
    viewing_id: UUID,
    data: ViewingUpdate,
) -> Viewing:
    viewing = await get_viewing(db, user, viewing_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(viewing, field, value)
    await db.flush()
    await db.refresh(viewing)
    return viewing


async def delete_viewing(
    db: AsyncSession, user: User, viewing_id: UUID
) -> None:
    viewing = await get_viewing(db, user, viewing_id)
    await db.delete(viewing)
    await db.flush()
