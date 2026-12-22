"""Прямое подключение sqlite3 ПР7, отдельное от Django ORM."""

import sqlite3
from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "tourgear.sqlite"


@contextmanager
def connection(path: Path = DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.create_function("casefold", 1, lambda x: str(x).casefold())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch(sql: str, params: tuple = ()) -> list:
    with connection() as conn:
        return conn.execute(sql, params).fetchall()
