"""SQL-выборки и адаптация sqlite3.Row для существующих шаблонов."""

from db.database import fetch, ROOT
from models import Equipment, Tourist, Loan

def equipment_list(query: str = "") -> list:
    return fetch(
        "SELECT * FROM equipment WHERE casefold(name) LIKE ? "
        "OR casefold(inventory_code) LIKE ? ORDER BY name",
        ("%" + query.casefold() + "%", "%" + query.casefold() + "%"),
    )


def loan_list() -> list[Loan]:
    rows = fetch(
        "SELECT l.*,e.name AS ename,e.inventory_code,e.weight_grams,"
        "e.daily_price,e.is_usable,t.name AS tname,t.email "
        "FROM loans l JOIN equipment e ON e.id=l.equipment_id "
        "JOIN tourists t ON t.id=l.tourist_id ORDER BY l.loan_date,l.id"
    )
    records = []
    for row in rows:
        equipment = Equipment(
            row["equipment_id"], row["ename"], row["inventory_code"],
            row["weight_grams"], row["daily_price"], row["is_usable"],
        )
        tourist = Tourist(row["tourist_id"], row["tname"], row["email"])
        records.append(
            Loan(
                row["id"], equipment, tourist, row["loan_date"], row["status"]
            )
        )
    return records


def available(day: str) -> list:
    return fetch(
        "SELECT * FROM equipment WHERE is_usable=1 AND id NOT IN "
        "(SELECT equipment_id FROM loans WHERE loan_date=? "
        "AND status='active') ORDER BY name",
        (day,),
    )


def query_reports() -> list[dict]:
    reports = []
    for part in (ROOT / "sql/queries.sql").read_text(encoding='utf-8').split(";"):
        if not part.strip():
            continue
        title, sql = part.strip().split("\n", 1)
        rows = fetch(sql)
        reports.append(
            {
                "title": title.removeprefix("-- "),
                "columns": rows[0].keys() if rows else [],
                "rows": [tuple(row) for row in rows],
            }
        )
    return reports
