"""Dashboard page: key numbers and charts."""
from collections import Counter

import pandas as pd
import streamlit as st

from database import candidates as candidate_db
from database import jobs as job_db
from database.seed import load_sample_jobs
from services.skill_extractor import parse_skill_list
from ui.styles import page_header


def render() -> None:
    page_header("Dashboard", "Overview of candidates, open jobs and the skills employers ask for.")

    jobs = job_db.get_all_jobs()
    # Count how often each skill appears across all job listings.
    demand = Counter(skill for job in jobs for skill in parse_skill_list(job["required_skills"]))

    col1, col2, col3 = st.columns(3)
    col1.metric("Candidates", candidate_db.count_candidates())
    col2.metric("Open jobs", len(jobs))
    col3.metric("Most requested skill", demand.most_common(1)[0][0] if demand else "-")

    if not jobs:
        st.info("No jobs yet. Load a set of sample listings to try the app, or add your own on the Jobs page.")
        if st.button("Load sample jobs", type="primary"):
            load_sample_jobs()
            st.rerun()
    else:
        left, right = st.columns(2)
        with left:
            st.subheader("Most requested skills")
            top_skills = pd.DataFrame(demand.most_common(10), columns=["Skill", "Jobs"]).set_index("Skill")
            st.bar_chart(top_skills)
        with right:
            st.subheader("Jobs by location")
            by_location = pd.DataFrame(job_db.jobs_by_location(), columns=["Location", "Jobs"]).set_index("Location")
            st.bar_chart(by_location)

    with st.expander("How SmartHire works"):
        st.markdown(
            """
1. **Create a candidate profile.** Upload a PDF resume and SmartHire detects the skills in it.
2. **Add job listings** with the skills each job requires.
3. **Match.** Each job gets a score that blends *skill coverage* with *TF-IDF text similarity*.
4. **Review** the top 5 jobs, plus the skills the candidate has and the ones they are missing.
            """
        )
