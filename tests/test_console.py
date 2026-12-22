"""Проверки реальных правил доступности и сохранения JSON."""

import pytest
from services import create_loan, cancel_loan, find_equipment, is_available
from storage import load_json, save_json
from utils import parse_date


def sample():
    from models import Equipment, Tourist

    return (
        [Equipment(1, "Палатка", "TG-001", 2000, 500)],
        [Tourist(1, "Анна", "anna@example.com")],
        [],
    )


def test_conflict_and_cancel():
    items, people, loans = sample()
    create_loan(items, people, loans, 1, 1, "2030-06-15")
    with pytest.raises(ValueError):
        create_loan(items, people, loans, 1, 1, "2030-06-15")
    cancel_loan(loans, 1)
    assert is_available(items[0], loans, "2030-06-15")


def test_missing_tourist():
    items, people, loans = sample()
    with pytest.raises(ValueError):
        create_loan(items, people, loans, 1, 999, "2030-06-15")


def test_search():
    items, _, _ = sample()
    assert len(find_equipment(items, "пал")) == 1


def test_json_roundtrip(tmp_path):
    items, _, _ = sample()
    save_json("equipment", [x.to_dict() for x in items], tmp_path)
    assert load_json("equipment", tmp_path) == [x.to_dict() for x in items]


def test_corrupt_json(tmp_path):
    (tmp_path / "equipment.json").write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError):
        load_json("equipment", tmp_path)


def test_invalid_date():
    with pytest.raises(ValueError):
        parse_date("2030-02-31")
