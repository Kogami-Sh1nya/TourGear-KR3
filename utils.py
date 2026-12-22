"""Проверка входных данных консоли."""

from datetime import date


def parse_date(value: str) -> str:
    """Проверить и нормализовать календарную дату."""
    return date.fromisoformat(value).isoformat()


def positive_int(value: str) -> int:
    """Преобразовать ввод в положительное целое число."""
    number = int(value)
    if number <= 0:
        raise ValueError("Число должно быть положительным")
    return number
