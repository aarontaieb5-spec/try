from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.apartment import Apartment, ApartmentStatus
from app.models.investigation import Investigation
from app.models.user import User
from app.schemas.apartment import ApartmentCreate, ApartmentUpdate


async def create_apartment(
    db: AsyncSession, user: User, data: ApartmentCreate
) -> Apartment:
    # Verify user owns the investigation
    result = await db.execute(
        select(Investigation).where(
            Investigation.id == data.investigation_id,
            Investigation.user_id == user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )
    apartment = Apartment(**data.model_dump(exclude_unset=True))
    db.add(apartment)
    await db.flush()
    await db.refresh(apartment)
    return apartment


async def get_apartment(
    db: AsyncSession, user: User, apartment_id: UUID
) -> Apartment:
    result = await db.execute(
        select(Apartment)
        .join(Investigation)
        .where(
            Apartment.id == apartment_id,
            Investigation.user_id == user.id,
        )
    )
    apartment = result.scalar_one_or_none()
    if not apartment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Apartment not found",
        )
    return apartment


async def list_apartments(
    db: AsyncSession,
    user: User,
    skip: int = 0,
    limit: int = 20,
    investigation_id: UUID | None = None,
    apt_status: ApartmentStatus | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    city: str | None = None,
) -> tuple[list[Apartment], int]:
    base = (
        select(Apartment)
        .join(Investigation)
        .where(Investigation.user_id == user.id)
    )
    count_base = (
        select(func.count())
        .select_from(Apartment)
        .join(Investigation)
        .where(Investigation.user_id == user.id)
    )

    if investigation_id:
        base = base.where(Apartment.investigation_id == investigation_id)
        count_base = count_base.where(Apartment.investigation_id == investigation_id)
    if apt_status:
        base = base.where(Apartment.status == apt_status)
        count_base = count_base.where(Apartment.status == apt_status)
    if min_price is not None:
        base = base.where(Apartment.price >= min_price)
        count_base = count_base.where(Apartment.price >= min_price)
    if max_price is not None:
        base = base.where(Apartment.price <= max_price)
        count_base = count_base.where(Apartment.price <= max_price)
    if city:
        base = base.where(Apartment.city == city)
        count_base = count_base.where(Apartment.city == city)

    total = (await db.execute(count_base)).scalar()
    q = base.order_by(Apartment.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(q)
    return list(result.scalars().all()), total


async def update_apartment(
    db: AsyncSession,
    user: User,
    apartment_id: UUID,
    data: ApartmentUpdate,
) -> Apartment:
    apartment = await get_apartment(db, user, apartment_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(apartment, field, value)
    await db.flush()
    await db.refresh(apartment)
    return apartment


async def delete_apartment(
    db: AsyncSession, user: User, apartment_id: UUID
) -> None:
    apartment = await get_apartment(db, user, apartment_id)
    await db.delete(apartment)
    await db.flush()
