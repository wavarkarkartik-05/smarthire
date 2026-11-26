"""SmartHire - AI-Based Resume and Job Matching System.

Run with:  streamlit run app.py
Streamlit re-runs this whole file from top to bottom every time the user clicks something.
"""
import streamlit as st

from database.connection import init_db
from ui.styles import apply_styles
from views import candidates, dashboard, jobs, matching

st.set_page_config(page_title="SmartHire", page_icon=":dart:", layout="wide")

init_db()        # create the database tables if they are missing
apply_styles()   # inject our small CSS file

PAGES = {
    "Dashboard": dashboard.render,
    "Candidates": candidates.render,
    "Jobs": jobs.render,
    "Job Matching": matching.render,
}

st.sidebar.title("SmartHire")
st.sidebar.caption("AI-based resume and job matching")
page = st.sidebar.radio("Navigate", list(PAGES), label_visibility="collapsed")

PAGES[page]()  # call the render() function of the chosen page
