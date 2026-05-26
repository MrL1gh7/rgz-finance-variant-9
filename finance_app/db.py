from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from finance_app.config import DATABASE_URL


@contextmanager
def get_connection():
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    schema_path = Path(__file__).resolve().parent.parent / "schema.sql"
    with get_connection() as conn:
        conn.execute(schema_path.read_text(encoding="utf-8"))

