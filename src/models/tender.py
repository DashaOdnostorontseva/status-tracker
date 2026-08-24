import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.db import Base


class TenderStatus(enum.Enum):
    """Статусы жизненного цикла тендера."""

    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    WON = "WON"
    LOST = "LOST"


_tender_status_enum = Enum(
    TenderStatus,
    name="tender_status",
    native_enum=True,
    create_type=True,
    validate_strings=True,
)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class Tender(TimestampMixin, Base):
    """Тендер и его актуальное состояние."""

    __tablename__ = "tenders"

    id: Mapped[uuid.UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[TenderStatus] = mapped_column(
        _tender_status_enum,
        nullable=False,
        default=TenderStatus.DRAFT,
        server_default=TenderStatus.DRAFT.value,
    )

    history: Mapped[list["TenderStatusHistory"]] = relationship(
        back_populates="tender",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class TenderStatusHistory(Base):
    """Запись аудита смены статуса тендера."""

    __tablename__ = "tender_status_history"

    id: Mapped[uuid.UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    tender_id: Mapped[uuid.UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("tenders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    old_status: Mapped[TenderStatus | None] = mapped_column(
        _tender_status_enum, nullable=True
    )
    new_status: Mapped[TenderStatus] = mapped_column(
        _tender_status_enum, nullable=False
    )
    changed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False, default="")
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    tender: Mapped[Tender] = relationship(back_populates="history")
