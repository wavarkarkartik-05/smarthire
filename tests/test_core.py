"""Run with:  python -m pytest -q   (from the project folder)"""
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from database import candidates as candidate_db
from database import jobs as job_db
from database.connection import init_db
from database.seed import SAMPLE_JOBS, load_sample_jobs
from services.matcher import compare_skills, rank_jobs
from services.resume_parser import extract_text_from_pdf
from services.skill_extractor import extract_skills, parse_skill_list

SAMPLE_PDF = Path(config.BASE_DIR) / "sample_data" / "sample_resume.pdf"


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Point the app at a throwaway database so tests never touch real data."""
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    init_db()


def test_extract_skills_whole_words_only():
    found = extract_skills("Built apps in JavaScript and C++ with sklearn")
    assert "JavaScript" in found and "C++" in found and "Scikit-learn" in found
    assert "Java" not in found  # "java" must not match inside "javascript"


def test_parse_skill_list_cleans_and_dedupes():
    assert parse_skill_list("python, SQL; postgres,  python") == ["Python", "SQL", "PostgreSQL"]


def test_compare_skills_is_case_insensitive():
    matched, missing = compare_skills(["python", "SQL"], ["Python", "Docker"])
    assert matched == ["Python"] and missing == ["Docker"]


def test_pdf_resume_to_skills():
    skills = extract_skills(extract_text_from_pdf(SAMPLE_PDF))
    for expected in ["Python", "SQL", "Power BI", "Scikit-learn"]:
        assert expected in skills


def test_bad_pdf_raises_friendly_error(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_text("not a pdf")
    with pytest.raises(ValueError):
        extract_text_from_pdf(bad)


def test_database_roundtrip_and_duplicate_email(temp_db):
    candidate_db.add_candidate("A", "a@x.com", "BTech", 1, "Python", "")
    assert candidate_db.count_candidates() == 1
    with pytest.raises(sqlite3.IntegrityError):
        candidate_db.add_candidate("B", "A@X.com", "", 0, "SQL", "")
    assert load_sample_jobs() == len(SAMPLE_JOBS) == job_db.count_jobs()
    assert job_db.jobs_by_location()[0][1] >= 1


def test_ranking_puts_best_job_first(temp_db):
    load_sample_jobs()
    candidate = {
        "skills": "Python, SQL, Excel, Power BI, Data Analysis, Statistics",
        "resume_text": "data analyst dashboards reporting",
    }
    results = rank_jobs(candidate, job_db.get_all_jobs())
    assert results[0].job["title"] == "Data Analyst"
    assert results[0].score > results[-1].score
    assert results[0].missing_skills == []
    assert len(rank_jobs(candidate, job_db.get_all_jobs(), top_n=5)) == 5


def test_empty_candidate_does_not_crash(temp_db):
    load_sample_jobs()
    results = rank_jobs({"skills": "", "resume_text": ""}, job_db.get_all_jobs())
    assert all(r.score == 0 for r in results)
