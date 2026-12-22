from rules import check_weight_limit, format_daily_price, get_equipment_status


class Equipment:
    def __init__(
        self,
        id: int,
        name: str,
        inventory_code: str,
        weight_grams: int,
        daily_price: int,
        is_usable: bool = True,
    ) -> None:
        if id <= 0 or weight_grams <= 0 or daily_price < 0 or not name.strip():
            raise ValueError("Некорректные характеристики снаряжения")
        if not inventory_code.strip():
            raise ValueError("Нужен инвентарный номер")
        self.id = id
        self.name = name.strip()
        self.inventory_code = inventory_code
        self.weight_grams = weight_grams
        self.daily_price = daily_price
        self._is_usable = bool(is_usable)

    @property
    def is_usable(self) -> bool:
        return self._is_usable

    def mark_damaged(self) -> None:
        self._is_usable = False

    def is_suitable_for(self, max_grams: int) -> bool:
        """Подходит ли снаряжение по массе."""
        return check_weight_limit(self.weight_grams, max_grams)

    def status_label(self) -> str:
        """Вернуть название технического состояния."""
        return get_equipment_status(self.is_usable)

    def price_label(self) -> str:
        """Вернуть цену в представлении для пользователя."""
        return format_daily_price(self.daily_price)

    @classmethod
    def from_data(cls, data: dict) -> "Equipment":
        """Восстановить экземпляр из словаря."""
        return cls(**data)

    def __str__(self) -> str:
        return f"{self.id}: {self.name} [{self.inventory_code}]"

    def to_dict(self) -> dict:
        return dict(
            id=self.id,
            name=self.name,
            inventory_code=self.inventory_code,
            weight_grams=self.weight_grams,
            daily_price=self.daily_price,
            is_usable=self.is_usable,
        )