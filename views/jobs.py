"""Jobs page: browse, add and delete job listings."""
import streamlit as st

from database import jobs as job_db
from database.seed import load_sample_jobs
from services.skill_extractor import ALL_SKILLS, extract_skills, parse_skill_list, skills_to_text
from ui.styles import page_header, skill_chips


def render() -> None:
    page_header("Jobs", "Add listings and list the skills each job requires.")
    tab_browse, tab_add = st.tabs(["Browse jobs", "Add a job"])
    with tab_browse:
        _browse_tab()
    with tab_add:
        _add_tab()


def _add_tab() -> None:
    with st.form("job_form"):
        col1, col2 = st.columns(2)
        title = col1.text_input("Job title *")
        company = col2.text_input("Company *")
        location = col1.text_input("Location", placeholder="e.g. Nagpur or Remote")
        description = st.text_area("Description", height=120)
        chosen = st.multiselect("Required skills *", ALL_SKILLS)
        extra = st.text_input("Other required skills (comma-separated)")
        detect = st.checkbox("Also detect skills mentioned in the description", value=True)
        submitted = st.form_submit_button("Add job", type="primary")

    if submitted:
        skills = parse_skill_list(", ".join(chosen) + "," + extra)
        if detect:
            skills = parse_skill_list(", ".join(skills + extract_skills(description)))
        if not title.strip() or not company.strip():
            st.error("Please enter a job title and company.")
        elif not skills:
            st.error("Please add at least one required skill.")
        else:
            job_db.add_job(title.strip(), company.strip(), location.strip(), description.strip(), skills_to_text(skills))
            st.success(f"Added {title.strip()} at {company.strip()}.")


def _browse_tab() -> None:
    jobs = job_db.get_all_jobs()
    if not jobs:
        st.info("No jobs yet. Add one in the other tab, or load sample listings.")
        if st.button("Load sample jobs", type="primary"):
            load_sample_jobs()
            st.rerun()
        return

    search = st.text_input("Search by title, company or skill").strip().lower()
    shown = [
        job for job in jobs
        if search in f'{job["title"]} {job["company"]} {job["required_skills"]}'.lower()
    ]
    st.caption(f"Showing {len(shown)} of {len(jobs)} jobs")

    for job in shown:
        with st.container(border=True):
            st.markdown(f'**{job["title"]}**  \n{job["company"]}, {job["location"] or "Location not set"}')
            if job["description"]:
                st.write(job["description"])
            skill_chips(parse_skill_list(job["required_skills"]))
            if st.button("Delete", key=f'delete-job-{job["id"]}'):
                job_db.delete_job(job["id"])
                st.rerun()
