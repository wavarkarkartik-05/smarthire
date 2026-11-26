-- SmartHire database schema (SQLite).
-- "IF NOT EXISTS" makes this safe to run every time the app starts.

CREATE TABLE IF NOT EXISTS candidates (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    name             TEXT    NOT NULL,
    email            TEXT    NOT NULL UNIQUE,   -- UNIQUE stops duplicate profiles
    education        TEXT,
    experience_years REAL    DEFAULT 0,
    skills           TEXT    NOT NULL DEFAULT '',  -- comma-separated, e.g. "Python, SQL"
    resume_text      TEXT    DEFAULT '',           -- raw text pulled from the PDF
    created_at       TEXT    DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jobs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    company         TEXT NOT NULL,
    location        TEXT,
    description     TEXT,
    required_skills TEXT NOT NULL,              -- comma-separated
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);
