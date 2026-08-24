from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.exceptions import InvalidStatusTransitionError, TenderNotFoundError
from src.models.tender import Tender, TenderStatus, TenderStatusHistory
from src.schemas.tender import TenderCreate, TenderStatusUpdate

# Разрешенные переходы state-machine. WON и LOST — терминальные.
ALLOWED_TRANSITIONS: dict[TenderStatus, frozenset[TenderStatus]] = {
    TenderStatus.DRAFT: frozenset({TenderStatus.ACTIVE}),
    TenderStatus.ACTIVE: frozenset({TenderStatus.ACTIVE, TenderStatus.WON, TenderStatus.LOST}),
    TenderStatus.WON: frozenset(),
    TenderStatus.LOST: frozenset(),
}

HISTORY_CREATION_REASON = "Создание тендера"


async def create_tender(
    session: AsyncSession, data: TenderCreate
) -> Tender:
    """Создает тендер в статусе DRAFT и первую запись истории в одной транзакции."""
    tender = Tender(
        title=data.title,
        description=data.description,
        status=TenderStatus.DRAFT,
    )
    session.add(tender)
    await session.flush()  # получаем tender.id до записи в историю

    session.add(
        TenderStatusHistory(
            tender_id=tender.id,
            old_status=None,
            new_status=TenderStatus.DRAFT,
            changed_by=data.changed_by,
            reason=HISTORY_CREATION_REASON,
        )
    )

    await session.commit()
    await session.refresh(tender)
    return tender


async def update_tender_status(
    session: AsyncSession,
    tender_id: UUID,
    data: TenderStatusUpdate,
) -> Tender:
    """Меняет статус тендера и пишет запись в историю.

    Обе операции выполняются в единой ACID-транзакции: при ошибке записи в
    историю изменение статуса откатывается.
    """
    tender = await session.get(Tender, tender_id)
    if tender is None:
        raise TenderNotFoundError(tender_id)

    allowed = ALLOWED_TRANSITIONS[tender.status]
    if data.new_status not in allowed:
        raise InvalidStatusTransitionError(tender.status, data.new_status)

    old_status = tender.status
    tender.status = data.new_status

    session.add(
        TenderStatusHistory(
            tender_id=tender.id,
            old_status=old_status,
            new_status=data.new_status,
            changed_by=data.changed_by,
            reason=data.reason,
        )
    )

    await session.commit()
    await session.refresh(tender)
    return tender
