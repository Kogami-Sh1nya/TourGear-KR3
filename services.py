"""Сценарии консольного приложения на объектной модели ПР3."""

from models import Equipment, Tourist, Loan
from utils import parse_date


def find_equipment(items: list[Equipment], query: str) -> list[Equipment]:
    """Найти экземпляры по названию или номеру."""
    query = query.casefold()
    return [
        x
        for x in items
        if query in x.name.casefold() or query in x.inventory_code.casefold()
    ]


def sort_equipment(items: list[Equipment]) -> list[Equipment]:
    """Упорядочить снаряжение по цене и названию."""
    return sorted(items, key=lambda x: (x.daily_price, x.name))


def filter_by_weight(items: list[Equipment], grams: int) -> list[Equipment]:
    """Отобрать экземпляры по предельной массе."""
    return [x for x in items if x.is_suitable_for(grams)]


def is_available(item: Equipment, loans: list[Loan], day: str) -> bool:
    """Проверить исправность и отсутствие активной выдачи на дату."""
    day = parse_date(day)
    return item.is_usable and not any(
        x.equipment.id == item.id
        and x.loan_date == day
        and x.is_active()
        for x in loans
    )


def create_loan(
    items: list[Equipment],
    people: list[Tourist],
    loans: list[Loan],
    equipment_id: int,
    tourist_id: int,
    day: str,
) -> Loan:
    """Создать выдачу при наличии туриста и свободного экземпляра."""
    item = next((x for x in items if x.id == equipment_id), None)
    person = next((x for x in people if x.id == tourist_id), None)
    if item is None or person is None:
        raise ValueError("Снаряжение или турист не найдены")
    if not is_available(item, loans, day):
        raise ValueError("Снаряжение недоступно на выбранную дату")
    loan = Loan(max((x.id for x in loans), default=0) + 1, item, person, day)
    loans.append(loan)
    return loan


def cancel_loan(loans: list[Loan], loan_id: int) -> None:
    """Отменить существующую активную выдачу."""
    loan = next((x for x in loans if x.id == loan_id), None)
    if loan is None:
        raise ValueError("Выдача не найдена")
    loan.cancel()


def add_equipment(
    items: list[Equipment], name: str, code: str, weight: int, price: int
) -> Equipment:
    """Добавить экземпляр с уникальным инвентарным номером."""
    if any(x.inventory_code == code for x in items):
        raise ValueError("Инвентарный номер уже существует")
    item = Equipment(
        max((x.id for x in items), default=0) + 1, name, code, weight, price
    )
    items.append(item)
    return item


def add_tourist(people: list[Tourist], name: str, email: str) -> Tourist:
    """Добавить туриста с уникальным email."""
    if any(x.email.casefold() == email.casefold() for x in people):
        raise ValueError("Email уже существует")
    person = Tourist(max((x.id for x in people), default=0) + 1, name, email)
    people.append(person)
    return person
