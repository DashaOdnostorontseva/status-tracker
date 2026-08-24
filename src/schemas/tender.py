from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.models.tender import TenderStatus


class TenderCreate(BaseModel):
    """Входные данные для создания тендера."""

    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=10000)
    changed_by: str = Field(min_length=1, max_length=255, description="Кто создаtт тендер")


class TenderStatusUpdate(BaseModel):
    """Входные данные для смены статуса тендера."""

    new_status: TenderStatus
    changed_by: str = Field(min_length=1, max_length=255, description="Кто меняет статус")
    reason: str = Field(default="", max_length=10000, description="Причина смены статуса")


class TenderRead(BaseModel):
    """Ответ API: представление тендера."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    status: TenderStatus
    created_at: datetime
    updated_at: datetime
