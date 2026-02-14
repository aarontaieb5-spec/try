from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.apartment import ApartmentStatus
from app.models.user import User
from app.schemas.apartment import ApartmentCreate, ApartmentRead, ApartmentUpdate
from app.schemas.common import PaginatedResponse
from app.services import apartment_service

router = APIRouter(prefix="/apartments", tags=["Apartments"])


@router.post("/", response_model=ApartmentRead, status_code=status.HTTP_201_CREATED)
async def create_apartment(
    data: ApartmentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new apartment listing."""
    return await apartment_service.create_apartment(db, current_user, data)


@router.get("/", response_model=PaginatedResponse[ApartmentRead])
async def list_apartments(
    skip: int = 0,
    limit: int = 20,
    investigation_id: UUID | None = None,
    apt_status: ApartmentStatus | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    city: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List apartments with optional filters."""
    items, total = await apartment_service.list_apartments(
        db,
        current_user,
        skip=skip,
        limit=limit,
        investigation_id=investigation_id,
        apt_status=apt_status,
        min_price=min_price,
        max_price=max_price,
        city=city,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.get("/{apartment_id}", response_model=ApartmentRead)
async def get_apartment(
    apartment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific apartment."""
    return await apartment_service.get_apartment(db, current_user, apartment_id)


@router.put("/{apartment_id}", response_model=ApartmentRead)
async def update_apartment(
    apartment_id: UUID,
    data: ApartmentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an apartment."""
    return await apartment_service.update_apartment(
        db, current_user, apartment_id, data
    )


@router.delete("/{apartment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_apartment(
    apartment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an apartment."""
    await apartment_service.delete_apartment(db, current_user, apartment_id)
