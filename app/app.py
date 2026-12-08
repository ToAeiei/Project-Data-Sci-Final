"""Bangkok Billboard Intelligence dashboard. Run from the repository root:

    python -m streamlit run app/app.py
"""
import streamlit as st

from common import style

st.set_page_config(page_title="Bangkok Billboard Intelligence", page_icon="📍", layout="wide")
style()

PAGES = [
    st.Page("conclusions.py", title="Conclusions", default=True),
    st.Page("planner.py", title="Campaign planner"),
    st.Page("explore.py", title="Explore a site"),
    st.Page("all_charts.py", title="All charts"),
]
current = st.navigation(PAGES, position="hidden")

# Big app title, then the page menu under it. Styled here, not in common.py, so a browser refresh applies it.
st.markdown("""<style>
  header[data-testid="stHeader"] {display: none !important;}
  .block-container {padding-top: 1.6rem !important;}
  [data-testid="stHeading"] h1 {font-size: 1.9rem !important; padding-top: .3rem;}
  .st-key-menu a[data-testid="stPageLink-NavLink"] {padding: .25rem .75rem; border-radius: .5rem;}
  .st-key-menu a[data-testid="stPageLink-NavLink"]:hover {background: rgba(151,166,195,.15);}
</style>
<h1 style="font-size: 3.1rem; font-weight: 800; line-height: 1.1; margin: 0 0 .5rem; padding: 0;
  letter-spacing: -0.01em">Bangkok Billboard Intelligence</h1>""", unsafe_allow_html=True)
with st.container(horizontal=True, gap="small", key="menu"):
    for p in PAGES:
        st.page_link(p, label=p.title)

current.run()
