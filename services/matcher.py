"""The "AI" part: scores how well a candidate fits each job.

Final score (0-100) combines two signals:

  1. Skill coverage  = (job skills the candidate has) / (job skills required)
     Easy to explain: "you have 4 of the 6 skills this job asks for".

  2. Text similarity = TF-IDF + cosine similarity between the candidate's text
     (skills + resume) and the job's text (title + skills + description).
     This catches related wording that exact skill matching misses.

     TF-IDF turns each document into a vector of numbers. Words that are frequent in one
     document but rare across all documents get a high weight (so "kubernetes" matters
     more than "work"). Cosine similarity then measures the angle between two vectors:
     1.0 = same direction (very similar), 0.0 = nothing in common.

  final = SKILL_WEIGHT * skill_coverage + TEXT_WEIGHT * text_similarity
"""
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from services.skill_extractor import parse_skill_list


@dataclass
class MatchResult:
    job: dict
    score: float          # final score, 0-100
    skill_score: float    # skill coverage, 0-100
    text_score: float     # TF-IDF similarity, 0-100
    matched_skills: list = field(default_factory=list)
    missing_skills: list = field(default_factory=list)


def compare_skills(candidate_skills: list[str], required_skills: list[str]):
    """Split a job's required skills into (matched, missing). Case-insensitive."""
    have = {skill.casefold() for skill in candidate_skills}
    matched = [skill for skill in required_skills if skill.casefold() in have]
    missing = [skill for skill in required_skills if skill.casefold() not in have]
    return matched, missing


def text_similarities(candidate_text: str, job_texts: list[str]) -> list[float]:
    """Cosine similarity (0-1) between the candidate text and each job text."""
    if not job_texts or not candidate_text.strip():
        return [0.0] * len(job_texts)
    try:
        # Fit on candidate + all jobs together so they share one vocabulary.
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        matrix = vectorizer.fit_transform([candidate_text] + job_texts)
    except ValueError:  # "empty vocabulary": the text had only stop words / symbols
        return [0.0] * len(job_texts)
    # Row 0 is the candidate, rows 1.. are the jobs.
    scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    return [float(score) for score in scores]


def rank_jobs(candidate: dict, jobs: list[dict], top_n: int | None = None) -> list[MatchResult]:
    """Score every job for one candidate and return them best-first."""
    candidate_skills = parse_skill_list(candidate["skills"])
    candidate_text = " ".join(candidate_skills) + " " + (candidate.get("resume_text") or "")

    job_texts = [
        f'{job["title"]} {job["required_skills"]} {job.get("description") or ""}' for job in jobs
    ]
    text_scores = text_similarities(candidate_text, job_texts)

    results = []
    for job, text_sim in zip(jobs, text_scores):
        required = parse_skill_list(job["required_skills"])
        matched, missing = compare_skills(candidate_skills, required)

        text_score = text_sim * 100
        if required:
            skill_score = len(matched) / len(required) * 100
            final = config.SKILL_WEIGHT * skill_score + config.TEXT_WEIGHT * text_score
        else:  # job lists no skills: fall back to text similarity alone
            skill_score = 0.0
            final = text_score

        results.append(
            MatchResult(job, round(final, 1), round(skill_score, 1), round(text_score, 1), matched, missing)
        )

    results.sort(key=lambda result: result.score, reverse=True)
    return results[:top_n] if top_n else results
