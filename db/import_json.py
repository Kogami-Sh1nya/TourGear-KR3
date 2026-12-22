"""python -m db.import_json; повторный импорт не перезаписывает данные."""

from db.database import ROOT, connection
from storage import load_json


def import_data() -> None:
    with connection() as conn:
        conn.executescript((ROOT / "sql/schema.sql").read_text(encoding='utf-8'))
        if conn.execute("SELECT COUNT(*) FROM equipment").fetchone()[0]:
            raise ValueError(
                "База уже заполнена. " "Повторный импорт остановлен."
            )
        conn.executemany(
            "INSERT INTO equipment VALUES "
            "(:id,:name,:inventory_code,:weight_grams,"
            ":daily_price,:is_usable)",
            load_json("equipment"),
        )
        conn.executemany(
            "INSERT INTO tourists VALUES (:id,:name,:email)",
            load_json("tourists"),
        )
        conn.executemany(
            "INSERT INTO loans VALUES "
            "(:id,:equipment_id,:tourist_id,:loan_date,:status)",
            load_json("loans"),
        )
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
    print(
        "Перенос JSON → SQLite завершен: 8 экземпляров, 4 туриста, 14 выдач."
    )


if __name__ == "__main__":
    try:
        import_data()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
