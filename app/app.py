"""Bangkok Billboard Intelligence dashboard. Run from the repository root:

    python -m streamlit run app/app.py
"""
import streamlit as st

from common import style

st.set_page_config(page_title="Bangkok Billboard Intelligence", page_icon="📍", layout="wide")
style()

pages = st.navigation([
    st.Page("conclusions.py", title="Conclusions", icon="📌", default=True),
    st.Page("planner.py", title="Campaign planner", icon="🗓️"),
    st.Page("explore.py", title="Explore a site", icon="🔎"),
    st.Page("all_charts.py", title="All charts", icon="📊"),
], position="top")
pages.run()
