from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.apartment import ApartmentSource, ApartmentStatus


class ApartmentCreate(BaseModel):
    investigation_id: UUID
    source: ApartmentSource = ApartmentSource.MANUAL
    source_id: str | None = None
    source_url: str | None = None
    address: str | None = None
    city: str | None = None
    neighborhood: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    price: int | None = None
    rooms: float | None = None
    size_sqm: int | None = None
    floor: int | None = None
    total_floors: int | None = None
    description: str | None = None
    has_parking: bool | None = None
    has_elevator: bool | None = None
    has_balcony: bool | None = None
    has_storage: bool | None = None
    is_furnished: bool | None = None
    has_ac: bool | None = None
    pet_friendly: bool | None = None
    image_urls: list[str] | None = None


class ApartmentUpdate(BaseModel):
    status: ApartmentStatus | None = None
    address: str | None = None
    price: int | None = None
    rooms: float | None = None
    size_sqm: int | None = None
    floor: int | None = None
    description: str | None = None
    has_parking: bool | None = None
    has_elevator: bool | None = None
    has_balcony: bool | None = None
    has_storage: bool | None = None
    is_furnished: bool | None = None
    has_ac: bool | None = None
    pet_friendly: bool | None = None
    image_urls: list[str] | None = None


class ApartmentRead(BaseModel):
    id: UUID
    investigation_id: UUID
    source: ApartmentSource
    source_id: str | None
    source_url: str | None
    status: ApartmentStatus
    address: str | None
    city: str | None
    neighborhood: str | None
    latitude: float | None
    longitude: float | None
    price: int | None
    rooms: float | None
    size_sqm: int | None
    floor: int | None
    total_floors: int | None
    description: str | None
    has_parking: bool | None
    has_elevator: bool | None
    has_balcony: bool | None
    has_storage: bool | None
    is_furnished: bool | None
    has_ac: bool | None
    pet_friendly: bool | None
    ai_score: float | None
    ai_summary: str | None
    ai_pros: list[str] | None
    ai_cons: list[str] | None
    image_urls: list[str] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
