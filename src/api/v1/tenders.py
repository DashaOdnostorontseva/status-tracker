from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_db
from src.schemas.tender import TenderCreate, TenderRead, TenderStatusUpdate
from src.services import tender_service

router = APIRouter(prefix="/api/v1/tenders", tags=["tenders"])


@router.post(
    "",
    response_model=TenderRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать тендер",
)
async def create_tender(
    payload: TenderCreate,
    db: AsyncSession = Depends(get_db),
) -> TenderRead:
    """Создает тендер в статусе DRAFT. Первая запись истории создается в той же транзакции."""
    tender = await tender_service.create_tender(db, payload)
    return TenderRead.model_validate(tender)


@router.patch(
    "/{tender_id}/status",
    response_model=TenderRead,
    summary="Изменить статус тендера",
)
async def update_tender_status(
    tender_id: UUID,
    payload: TenderStatusUpdate,
    db: AsyncSession = Depends(get_db),
) -> TenderRead:
    """Меняет статус тендера согласно правилам state-machine и фиксирует изменение в истории."""
    tender = await tender_service.update_tender_status(db, tender_id, payload)
    return TenderRead.model_validate(tender)
