from uuid import UUID

from src.models.tender import TenderStatus


class TenderNotFoundError(Exception):
    """Запрошенный тендер не существует."""

    def __init__(self, tender_id: UUID) -> None:
        self.tender_id = tender_id
        super().__init__(f"Тендер с id={tender_id} не найден")


class InvalidStatusTransitionError(Exception):
    """Переход между статусами не разрешен state-machine сервиса."""

    def __init__(self, old_status: TenderStatus, new_status: TenderStatus) -> None:
        self.old_status = old_status
        self.new_status = new_status
        super().__init__(
            f"Недопустимый переход статуса: {old_status.value} -> {new_status.value}"
        )
