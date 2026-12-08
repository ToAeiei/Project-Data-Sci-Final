"""All nine analysis charts (the team's original Insights view)."""
import streamlit as st

from common import OUTPUT, footer
from insights_charts import INSIGHT_CHARTS

st.title("All analysis charts")
st.caption("The full set of exploratory and model charts behind the conclusions.")
title = st.selectbox("Chart", list(INSIGHT_CHARTS))
INSIGHT_CHARTS[title]()
with st.expander("Written findings from this week"):
    report = (OUTPUT / "04_eda/findings.md").read_text(encoding="utf-8")
    st.markdown(report.partition("\n")[2].strip())
footer()
