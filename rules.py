"""Три функции ПР1, сохраняемые на всех последующих этапах."""


def get_equipment_status(is_usable: bool) -> str:
    """Показать техническое состояние экземпляра."""
    if is_usable:
        return "Исправно"
    return "На ремонте"


def check_weight_limit(weight_grams: int, max_grams: int) -> bool:
    """Проверить попадание массы в допустимый предел переноски."""
    return 0 < weight_grams <= max_grams


def format_daily_price(daily_price: int) -> str:
    """Сформировать понятное представление стоимости за день."""
    return f"{daily_price} руб. / день"
