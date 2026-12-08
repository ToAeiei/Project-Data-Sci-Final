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

# Title bar + tab bar. The CSS lives here (not in common.py) so a browser refresh always applies it.
st.markdown("""<style>
  header[data-testid="stHeader"] {display: none !important;}
  .block-container {padding-top: 0 !important;}
  div[data-testid="stElementContainer"]:has(style):not(:has(div.appbar, div.pagehead, h1, h2, h3, p, span, img)) {
    display: none !important;}
  .appbar {margin: 0 calc(50% - 50vw); padding: 1.35rem calc(50vw - 50% + .2rem);
    background: #2C4A6E; color: #fff; display: flex; align-items: center; gap: 1rem;
    border-bottom: 4px solid #E4572E;}
  .appbar .logo {width: 44px; height: 44px; flex: none; background: #fff; border-radius: 6px; display: inline-flex;
    flex-direction: column; justify-content: center; align-items: center; gap: 5px;
    box-shadow: 3px 3px 0 rgba(0,0,0,.35);}
  .appbar .logo i {display: block; width: 20px; height: 3px; background: #2C4A6E;}
  .appbar .title {font-weight: 800; font-size: 2.3rem; letter-spacing: .03em; line-height: 1.1;}
  .st-key-tabs {width: 100vw !important; max-width: 100vw !important; margin: 0 calc(50% - 50vw) .4rem;
    padding: .6rem calc(50vw - 50%); background: #E9EDF2; border-bottom: 1px solid #D5DCE5;}
  .st-key-tabs a[data-testid="stPageLink-NavLink"] {background: #fff; border: 1px solid #C9D2DE; border-radius: 6px;
    padding: .35rem 1.05rem; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,.06);
    transition: background .15s, border-color .15s, transform .15s;}
  .st-key-tabs a[data-testid="stPageLink-NavLink"] p {color: #2C4A6E; font-weight: 700; font-size: .95rem;}
  .st-key-tabs a[data-testid="stPageLink-NavLink"]:hover {background: #F3F6FA; border-color: #2C4A6E;
    transform: translateY(-1px);}
  @media (max-width: 700px) {.appbar .title {font-size: 1.4rem;}}
</style>
<div class="appbar"><span class="logo"><i></i><i></i><i></i></span>
  <span class="title">BANGKOK BILLBOARD INTELLIGENCE</span></div>""", unsafe_allow_html=True)
active = next(i for i, p in enumerate(PAGES, 1) if p.title == current.title)
st.markdown(f"""<style>.st-key-tabs > div:nth-child({active}) a {{background:#2C4A6E !important;
  border-color:#2C4A6E !important;}} .st-key-tabs > div:nth-child({active}) a p {{color:#fff !important;}}</style>""",
            unsafe_allow_html=True)
with st.container(horizontal=True, gap="small", key="tabs"):
    for p in PAGES:
        st.page_link(p, label=p.title)

current.run()
