"""Opens SQLite connections and creates the tables on first run."""
import sqlite3
from contextlib import contextmanager

import config  # we read config.DB_PATH at call time so tests can point to a temp DB


@contextmanager
def get_connection():
    """Open a connection, commit on success, roll back on error, always close.

    Usage:
        with get_connection() as conn:
            conn.execute("SELECT ...")
    """
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name: row["title"]
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create the tables if they do not exist yet."""
    schema = config.SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema)
