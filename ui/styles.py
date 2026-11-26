"""Small UI helpers: custom CSS, page headers and coloured skill "chips"."""
import html

import streamlit as st

CSS = """
<style>
.block-container { padding-top: 2rem; max-width: 1150px; }
[data-testid="stMetric"] {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px 18px;
}
.page-subtitle { color: #64748B; margin: -0.6rem 0 1.5rem 0; }
.chip {
    display: inline-block; padding: 2px 10px; margin: 2px 4px 2px 0;
    border-radius: 999px; font-size: 0.82rem; font-weight: 500;
}
.chip-match   { background: #DCFCE7; color: #166534; }
.chip-missing { background: #FEE2E2; color: #991B1B; }
.chip-neutral { background: #E0E7FF; color: #3730A3; }
.score { font-size: 1.9rem; font-weight: 700; text-align: right; line-height: 1.1; }
.score-label { color: #64748B; font-size: 0.8rem; text-align: right; }
</style>
"""


def apply_styles() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str) -> None:
    st.title(title)
    st.markdown(f'<p class="page-subtitle">{html.escape(subtitle)}</p>', unsafe_allow_html=True)


def skill_chips(skills: list[str], kind: str = "neutral") -> None:
    """Show skills as coloured pills. kind = 'match' (green), 'missing' (red) or 'neutral'."""
    if not skills:
        st.caption("None")
        return
    # html.escape() stops user-typed text from injecting HTML into the page (XSS safety).
    chips = "".join(f'<span class="chip chip-{kind}">{html.escape(s)}</span>' for s in skills)
    st.markdown(chips, unsafe_allow_html=True)


def score_color(score: float) -> str:
    if score >= 70:
        return "#16A34A"  # green
    if score >= 40:
        return "#D97706"  # amber
    return "#DC2626"      # red
