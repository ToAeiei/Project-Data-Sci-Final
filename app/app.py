"""Bangkok Billboard Intelligence dashboard. Run from the repository root:

    python -m streamlit run app/app.py
"""
import streamlit as st

from common import style

st.set_page_config(page_title="Bangkok Billboard Intelligence", page_icon="📍", layout="wide")
style()

pages = st.navigation([
    st.Page("conclusions.py", title="Conclusions", default=True),
    st.Page("planner.py", title="Campaign planner"),
    st.Page("explore.py", title="Explore a site"),
    st.Page("all_charts.py", title="All charts"),
], position="top")
# Big app title above every page. Styled here, not in common.py, so a browser refresh applies it.
st.markdown("""<style>[data-testid="stHeading"] h1 {font-size: 1.9rem !important; padding-top: .3rem;}</style>
<h1 style="font-size: 3.1rem; font-weight: 800; line-height: 1.1; margin: 0 0 .4rem; padding: 0;
  letter-spacing: -0.01em">Bangkok Billboard Intelligence</h1>""", unsafe_allow_html=True)

pages.run()
