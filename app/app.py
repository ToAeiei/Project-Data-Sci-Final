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

# Title bar + tab bar (our own, so it can look like an app header rather than Streamlit's menu)
st.markdown("""<div class="appbar"><div class="brand"><span class="logo"><i></i><i></i><i></i></span>
  BANGKOK BILLBOARD INTELLIGENCE</div><div class="meta">BMA CCTV · 25–31 Aug 2026</div></div>""",
            unsafe_allow_html=True)
active = next(i for i, p in enumerate(PAGES, 1) if p.title == current.title)
st.markdown(f"""<style>.st-key-tabs > div:nth-child({active}) a {{background:#2C4A6E !important;
  border-color:#2C4A6E !important;}} .st-key-tabs > div:nth-child({active}) a p {{color:#fff !important;}}</style>""",
            unsafe_allow_html=True)
with st.container(horizontal=True, gap="small", key="tabs"):
    for p in PAGES:
        st.page_link(p, label=p.title)

current.run()
