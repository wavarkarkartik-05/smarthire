"""All SQL for the `candidates` table lives here.

Every query uses `?` placeholders instead of string formatting. SQLite fills them in
safely, which protects the app from SQL injection.
"""
from database.connection import get_connection


def add_candidate(name, email, education, experience_years, skills, resume_text=""):
    """Insert a candidate and return the new id.

    Raises sqlite3.IntegrityError if the email already exists.
    """
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO candidates (name, email, education, experience_years, skills, resume_text)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, email.lower(), education, experience_years, skills, resume_text),
        )
        return cursor.lastrowid


def get_all_candidates():
    """Return every candidate as a list of dicts, newest first."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM candidates ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def delete_candidate(candidate_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))


def count_candidates():
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM candidates").fetchone()[0]
