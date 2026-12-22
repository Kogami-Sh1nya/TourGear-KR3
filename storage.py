"""Чтение и атомарная замена JSON-файлов учебного хранилища."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_json(name: str, directory: Path = DATA_DIR) -> list[dict]:
    """Прочитать список записей JSON без изменения исходного файла."""
    with (directory / f"{name}.json").open(encoding="utf-8") as stream:
        result = json.load(stream)
    if not isinstance(result, list):
        raise ValueError("JSON должен содержать список записей")
    return result


def save_json(
    name: str, records: list[dict], directory: Path = DATA_DIR
) -> None:
    """Атомарно заменить один JSON-файл."""
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{name}.json"
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(target)


def load_all(directory: Path = DATA_DIR) -> tuple[list, list, list]:
    """Восстановить объекты и ссылки между ними из JSON."""
    from models import Equipment, Tourist, Loan

    items = [
        Equipment.from_data(row) for row in load_json("equipment", directory)
    ]
    people = [
        Tourist.from_data(row) for row in load_json("tourists", directory)
    ]
    by_item = {x.id: x for x in items}
    by_person = {x.id: x for x in people}
    loans = []
    try:
        for row in load_json("loans", directory):
            loans.append(
                Loan(
                    row["id"],
                    by_item[row["equipment_id"]],
                    by_person[row["tourist_id"]],
                    row["loan_date"],
                    row["status"],
                )
            )
    except (KeyError, TypeError) as error:
        raise ValueError("Нарушены связи JSON-записей") from error
    return items, people, loans


def save_objects(name: str, objects: list, directory: Path = DATA_DIR) -> None:
    """Преобразовать объекты в словари и сохранить JSON."""
    save_json(name, [x.to_dict() for x in objects], directory)
