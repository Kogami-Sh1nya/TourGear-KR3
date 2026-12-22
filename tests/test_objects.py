import pytest
from storage import load_all, load_json, save_objects
from models import Equipment, Tourist, Loan


def test_links_survive_json(tmp_path):
    gear = Equipment(1, "Рюкзак", "R-1", 1000, 200)
    tourist = Tourist(1, "Турист", "user@example.com")
    loan = Loan(1, gear, tourist, "2030-06-15")
    for name, objects in [
        ("equipment", [gear]),
        ("tourists", [tourist]),
        ("loans", [loan]),
    ]:
        save_objects(name, objects, tmp_path)
    items, people, loans = load_all(tmp_path)
    assert loans[0].equipment is items[0]
    assert loans[0].tourist is people[0]
    assert "Рюкзак" in str(loans[0])
    loans[0].complete()
    assert loans[0].status == "completed"


def test_encapsulation():
    item = Equipment(1, "Коврик", "K-1", 200, 80)
    item.mark_damaged()
    assert not item.is_usable
    with pytest.raises(AttributeError):
        item.is_usable = True


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_json("equipment", tmp_path)
