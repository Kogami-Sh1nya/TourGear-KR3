"""Выдача объединяет объекты Equipment и Tourist посредством композиции."""

from utils import parse_date
from .equipment import Equipment
from .tourist import Tourist


class Loan:
    STATUSES = ("active", "cancelled", "completed")

    def __init__(
        self,
        id: int,
        equipment: Equipment,
        tourist: Tourist,
        loan_date: str,
        status: str = "active",
    ) -> None:
        if id <= 0 or status not in self.STATUSES:
            raise ValueError("Некорректная выдача")
        self.id = id
        self.equipment = equipment
        self.tourist = tourist
        self.loan_date = parse_date(loan_date)
        self._status = status

    @property
    def status(self) -> str:
        return self._status

    def is_active(self) -> bool:
        """Проверить, что выдача еще активна."""
        return self.status == "active"

    def cancel(self) -> None:
        if not self.is_active():
            raise ValueError("Отменить можно только активную выдачу")
        self._status = "cancelled"

    def complete(self) -> None:
        if not self.is_active():
            raise ValueError("Завершить можно только активную выдачу")
        self._status = "completed"

    def __str__(self) -> str:
        return (
            f"Выдача {self.id}: {self.equipment.name} → "
            f"{self.tourist.name}, {self.loan_date}, {self.status}"
        )

    def to_dict(self) -> dict:
        return dict(
            id=self.id,
            equipment_id=self.equipment.id,
            tourist_id=self.tourist.id,
            loan_date=self.loan_date,
            status=self.status,
        )