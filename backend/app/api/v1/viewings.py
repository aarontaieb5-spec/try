from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.models.viewing import ViewingStatus
from app.schemas.common import PaginatedResponse
from app.schemas.viewing import ViewingCreate, ViewingRead, ViewingUpdate
from app.services import viewing_service

router = APIRouter(prefix="/viewings", tags=["Viewings"])


@router.post("/", response_model=ViewingRead, status_code=status.HTTP_201_CREATED)
async def create_viewing(
    data: ViewingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Schedule a new apartment viewing."""
    return await viewing_service.create_viewing(db, current_user, data)


@router.get("/", response_model=PaginatedResponse[ViewingRead])
async def list_viewings(
    skip: int = 0,
    limit: int = 20,
    viewing_status: ViewingStatus | None = None,
    upcoming_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List viewings with optional filters."""
    items, total = await viewing_service.list_viewings(
        db,
        current_user,
        skip=skip,
        limit=limit,
        viewing_status=viewing_status,
        upcoming_only=upcoming_only,
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.get("/{viewing_id}", response_model=ViewingRead)
async def get_viewing(
    viewing_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific viewing."""
    return await viewing_service.get_viewing(db, current_user, viewing_id)


@router.put("/{viewing_id}", response_model=ViewingRead)
async def update_viewing(
    viewing_id: UUID,
    data: ViewingUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a viewing."""
    return await viewing_service.update_viewing(db, current_user, viewing_id, data)


@router.delete("/{viewing_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_viewing(
    viewing_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a viewing."""
    await viewing_service.delete_viewing(db, current_user, viewing_id)
