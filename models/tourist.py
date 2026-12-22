class Tourist:
    def __init__(self, id: int, name: str, email: str) -> None:
        if id <= 0 or not name.strip() or "@" not in email:
            raise ValueError("Некорректные данные туриста")
        self.id = id
        self.name = name.strip()
        self.email = email

    @classmethod
    def from_data(cls, data: dict) -> "Tourist":
        """Восстановить туриста из словаря."""
        return cls(**data)

    def __str__(self) -> str:
        return f"{self.id}: {self.name} <{self.email}>"

    def to_dict(self) -> dict:
        return dict(id=self.id, name=self.name, email=self.email)