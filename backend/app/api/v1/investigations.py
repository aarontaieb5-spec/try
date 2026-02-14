from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.investigation import (
    InvestigationCreate,
    InvestigationRead,
    InvestigationUpdate,
)
from app.services import investigation_service

router = APIRouter(prefix="/investigations", tags=["Investigations"])


@router.post(
    "/", response_model=InvestigationRead, status_code=status.HTTP_201_CREATED
)
async def create_investigation(
    data: InvestigationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new investigation."""
    return await investigation_service.create_investigation(db, current_user, data)


@router.get("/", response_model=PaginatedResponse[InvestigationRead])
async def list_investigations(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all investigations for the current user."""
    items, total = await investigation_service.list_investigations(
        db, current_user, skip, limit
    )
    return PaginatedResponse(items=items, total=total, skip=skip, limit=limit)


@router.get("/{investigation_id}", response_model=InvestigationRead)
async def get_investigation(
    investigation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific investigation."""
    return await investigation_service.get_investigation(
        db, current_user, investigation_id
    )


@router.put("/{investigation_id}", response_model=InvestigationRead)
async def update_investigation(
    investigation_id: UUID,
    data: InvestigationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an investigation."""
    return await investigation_service.update_investigation(
        db, current_user, investigation_id, data
    )


@router.delete("/{investigation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_investigation(
    investigation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an investigation."""
    await investigation_service.delete_investigation(
        db, current_user, investigation_id
    )
