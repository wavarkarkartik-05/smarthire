"""Candidate page: create a profile (optionally from a PDF resume) and list profiles."""
import sqlite3

import pandas as pd
import streamlit as st

from database import candidates as candidate_db
from services.resume_parser import extract_text_from_pdf
from services.skill_extractor import ALL_SKILLS, extract_skills, parse_skill_list, skills_to_text
from ui.styles import page_header, skill_chips


def render() -> None:
    page_header("Candidates", "Create a profile from a resume or by hand.")
    tab_create, tab_list = st.tabs(["Create profile", "All candidates"])
    with tab_create:
        _create_profile_tab()
    with tab_list:
        _candidate_list_tab()


def _create_profile_tab() -> None:
    # Step 1: the uploader sits OUTSIDE the form so skills can be extracted as soon as a file is chosen.
    uploaded = st.file_uploader("Resume (PDF, optional)", type=["pdf"])
    extracted, resume_text = [], ""

    if uploaded is not None:
        try:
            resume_text = extract_text_from_pdf(uploaded)
        except ValueError as error:
            st.error(str(error))
        else:
            if not resume_text:
                st.warning("No text found. This may be a scanned image. Add skills manually below.")
            else:
                extracted = extract_skills(resume_text)
                st.success(f"Detected {len(extracted)} skills. Review them below before saving.")

    # A new key per file makes Streamlit re-apply `default=` when a different resume is uploaded.
    file_key = f"{uploaded.name}-{uploaded.size}" if uploaded else "no-file"

    # Step 2: the form. Nothing is saved until the user clicks the submit button.
    with st.form("candidate_form"):
        col1, col2 = st.columns(2)
        name = col1.text_input("Full name *")
        email = col2.text_input("Email *")
        education = col1.text_input("Education", placeholder="e.g. B.Tech Computer Science")
        experience = col2.number_input("Years of experience", min_value=0.0, max_value=50.0, step=0.5)
        options = sorted(set(ALL_SKILLS) | set(extracted))
        chosen = st.multiselect("Skills *", options, default=extracted, key=f"skills-{file_key}")
        extra = st.text_input("Other skills (comma-separated)", placeholder="e.g. Figma, Airflow")
        submitted = st.form_submit_button("Save profile", type="primary")

    if submitted:
        skills = parse_skill_list(", ".join(chosen) + "," + extra)
        if not name.strip() or "@" not in email:
            st.error("Please enter a name and a valid email address.")
        elif not skills:
            st.error("Please add at least one skill.")
        else:
            try:
                candidate_db.add_candidate(
                    name.strip(), email.strip(), education.strip(), experience,
                    skills_to_text(skills), resume_text,
                )
                st.success(f"Saved profile for {name.strip()}. Open Job Matching to see their best jobs.")
            except sqlite3.IntegrityError:
                st.error("A candidate with this email already exists.")


def _candidate_list_tab() -> None:
    candidates = candidate_db.get_all_candidates()
    if not candidates:
        st.info("No candidates yet. Create the first profile in the other tab.")
        return

    table = pd.DataFrame(
        {
            "Name": [c["name"] for c in candidates],
            "Email": [c["email"] for c in candidates],
            "Education": [c["education"] for c in candidates],
            "Experience (yrs)": [c["experience_years"] for c in candidates],
            "Skills": [c["skills"] for c in candidates],
        }
    )
    st.dataframe(table, hide_index=True)

    st.subheader("Remove a candidate")
    by_id = {c["id"]: c for c in candidates}
    selected = st.selectbox(
        "Candidate", list(by_id), format_func=lambda i: f'{by_id[i]["name"]} ({by_id[i]["email"]})'
    )
    skill_chips(parse_skill_list(by_id[selected]["skills"]))
    if st.button("Delete candidate"):
        candidate_db.delete_candidate(selected)
        st.rerun()
