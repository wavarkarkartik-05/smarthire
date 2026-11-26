"""All SQL for the `jobs` table lives here."""
from database.connection import get_connection


def add_job(title, company, location, description, required_skills):
    """Insert a job and return the new id."""
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO jobs (title, company, location, description, required_skills)
               VALUES (?, ?, ?, ?, ?)""",
            (title, company, location, description, required_skills),
        )
        return cursor.lastrowid


def get_all_jobs():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def delete_job(job_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))


def count_jobs():
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]


def jobs_by_location():
    """Aggregate query: how many jobs are in each location?  (GROUP BY example)"""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT COALESCE(NULLIF(TRIM(location), ''), 'Unspecified') AS place,
                      COUNT(*) AS total
               FROM jobs
               GROUP BY place
               ORDER BY total DESC, place"""
        ).fetchall()
    return [(row["place"], row["total"]) for row in rows]
