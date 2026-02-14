import enum
import uuid

from sqlalchemy import (
    Boolean,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ApartmentSource(str, enum.Enum):
    YAD2 = "yad2"
    MADLAN = "madlan"
    MANUAL = "manual"


class ApartmentStatus(str, enum.Enum):
    NEW = "new"
    REVIEWED = "reviewed"
    INTERESTED = "interested"
    VIEWING_SCHEDULED = "viewing_scheduled"
    VISITED = "visited"
    REJECTED = "rejected"
    APPLIED = "applied"


class Apartment(TimestampMixin, Base):
    __tablename__ = "apartments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    investigation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("investigations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source: Mapped[ApartmentSource] = mapped_column(
        SAEnum(ApartmentSource), nullable=False
    )
    source_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    status: Mapped[ApartmentStatus] = mapped_column(
        SAEnum(ApartmentStatus), default=ApartmentStatus.NEW, nullable=False
    )

    # Location
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    neighborhood: Mapped[str | None] = mapped_column(String(100), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Details
    price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rooms: Mapped[float | None] = mapped_column(Float, nullable=True)
    size_sqm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    floor: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_floors: Mapped[int | None] = mapped_column(Integer, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Features
    has_parking: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    has_elevator: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    has_balcony: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    has_storage: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_furnished: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    has_ac: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    pet_friendly: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    # AI analysis
    ai_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_pros: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    ai_cons: Mapped[list | None] = mapped_column(JSONB, nullable=True)

    # Images
    image_urls: Mapped[list | None] = mapped_column(JSONB, nullable=True)

    # Raw scraped data
    raw_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Relationships
    investigation = relationship("Investigation", back_populates="apartments")
    viewings = relationship("Viewing", back_populates="apartment", lazy="selectin")
