import sqlite3
import pytest
from db.database import connection, ROOT
from db.repository import query_reports, available


def test_twelve_queries():
    assert len(query_reports()) == 12


def test_availability_and_foreign_keys(tmp_path):
    assert 1 not in [x["id"] for x in available("2030-06-15")]
    assert 3 in [x["id"] for x in available("2030-06-15")]
    assert 8 not in [x["id"] for x in available("2030-06-15")]
    with connection(tmp_path / "test.sqlite") as conn:
        conn.executescript((ROOT / "sql/schema.sql").read_text(encoding='utf-8'))
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO loans VALUES (1,999,999,'2030-06-15'," "'active')"
            )


@pytest.mark.django_db
def test_bad_date(client):
    response = client.get("/equipment/available/?date=wrong")
    assert response.status_code == 200
    assert "Введите существующую дату" in response.content.decode()


@pytest.mark.django_db
def test_search_injection(client):
    response = client.get("/equipment/", {"q": "' OR 1=1 --"})
    assert response.status_code == 200
    assert "Снаряжение не найдено" in response.content.decode()
