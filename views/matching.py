"""Job Matching page: pick a candidate, see the top 5 jobs and the skill gaps."""
from collections import Counter

import pandas as pd
import streamlit as st

import config
from database import candidates as candidate_db
from database import jobs as job_db
from services.matcher import MatchResult, rank_jobs
from services.skill_extractor import parse_skill_list
from ui.styles import page_header, score_color, skill_chips


def render() -> None:
    page_header("Job Matching", "See which jobs fit a candidate best and what skills are missing.")

    candidates = candidate_db.get_all_candidates()
    jobs = job_db.get_all_jobs()
    if not candidates:
        st.info("Create a candidate profile first (Candidates page).")
        return
    if not jobs:
        st.info("Add some job listings first (Jobs page).")
        return

    by_id = {c["id"]: c for c in candidates}
    selected = st.selectbox("Candidate", list(by_id), format_func=lambda i: by_id[i]["name"])
    candidate = by_id[selected]

    st.markdown("**Candidate skills**")
    skill_chips(parse_skill_list(candidate["skills"]))

    all_results = rank_jobs(candidate, jobs)          # every job, best first
    top = all_results[: config.TOP_N_JOBS]            # keep the best 5

    st.subheader(f"Top {len(top)} recommended jobs")
    for rank, result in enumerate(top, start=1):
        _job_card(rank, result)

    _skill_gap_summary(top)

    with st.expander("Scores for all jobs"):
        st.dataframe(
            pd.DataFrame(
                {
                    "Job": [r.job["title"] for r in all_results],
                    "Company": [r.job["company"] for r in all_results],
                    "Match %": [r.score for r in all_results],
                    "Skill match %": [r.skill_score for r in all_results],
                    "Text similarity %": [r.text_score for r in all_results],
                }
            ),
            hide_index=True,
        )


def _job_card(rank: int, result: MatchResult) -> None:
    job = result.job
    with st.container(border=True):
        left, right = st.columns([4, 1])
        left.markdown(f'#### {rank}. {job["title"]}')
        left.caption(f'{job["company"]}, {job["location"] or "Location not set"}')
        right.markdown(
            f'<div class="score" style="color:{score_color(result.score)}">{result.score:.0f}%</div>'
            f'<div class="score-label">match</div>',
            unsafe_allow_html=True,
        )
        st.progress(min(int(result.score), 100))
        st.caption(f"Skill coverage {result.skill_score:.0f}%  |  Text similarity {result.text_score:.0f}%")

        col_match, col_missing = st.columns(2)
        with col_match:
            st.markdown("**Matching skills**")
            skill_chips(result.matched_skills, "match")
        with col_missing:
            st.markdown("**Missing skills**")
            skill_chips(result.missing_skills, "missing")


def _skill_gap_summary(top: list[MatchResult]) -> None:
    """Which missing skills show up most often across the recommended jobs?"""
    gaps = Counter(skill for result in top for skill in result.missing_skills)
    if not gaps:
        return
    st.subheader("Skills to learn next")
    st.caption("Missing skills that appear most often in the recommended jobs.")
    for skill, count in gaps.most_common(5):
        st.write(f"**{skill}**: missing in {count} of {len(top)} jobs")
