"""Campaign planner: a preset or custom weights -> five sites with the hours to book."""
import pandas as pd
import streamlit as st

from common import DEFAULT_WEIGHTS, FACTORS, bangkok_map, chip, footer, hours_text, load

D = load()
sites = D["sites"]
st.title("Campaign planner")
st.caption("Choose a campaign type, or set your own weights, to get five sites and the hours to book.")
shortlist = D["shortlist"]
options = list(shortlist.preset.unique()) + ["Custom weights"]
choice = st.pills("Campaign", options, default=options[0], key="campaign", label_visibility="collapsed") or options[0]
if choice == "Custom weights":
    cols = st.columns(5)
    w = {k: c.slider(FACTORS[k], 0, 100, DEFAULT_WEIGHTS[k], key=f"w_{k}") for c, k in zip(cols, FACTORS)}
    if sum(w.values()) == 0:
        st.info("Give at least one factor a weight above zero to see a shortlist.")
        pick = None
    else:
        scored = sites.assign(score=sites[list(w)].mul(pd.Series(w)).sum(axis=1) * 100 / sum(w.values()))
        pick = scored.sort_values(["score", "site_id"], ascending=[False, True]).head(5).assign(rank=range(1, 6))
else:
    p = shortlist[shortlist.preset.eq(choice)][["site_id", "rank", "score"]]
    pick = p.merge(sites.drop(columns=["rank", "score"]), on="site_id").sort_values("rank")
if pick is not None:
    left, right = st.columns([1, 1.25])
    with left:
        for r in pick.itertuples():
            st.markdown(f"""<div class="card" style="margin-bottom:8px;padding:.7rem 1rem">
              <div style="display:flex;justify-content:space-between;align-items:baseline">
                <h4 style="margin:0">#{r.rank} {r.short}</h4><b>{r.score:.0f}</b></div>
              {chip(r.site_type)}
              <div class="meta" style="margin-top:.3rem">Weekdays {hours_text(r.best_hours_weekday)} ·
              Weekends {hours_text(r.best_hours_weekend)}</div></div>""", unsafe_allow_html=True)
        out = pick[["rank", "site_name", "site_type", "score", "best_hours_weekday", "best_hours_weekend"]].round(1)
        st.download_button("⬇ Download this shortlist (CSV)", out.to_csv(index=False), "billboard_shortlist.csv",
                           "text/csv")
    with right:
        bangkok_map(sites, height=430, highlight=pick)
        st.caption("Rings and numbers = this shortlist (ranked for the chosen campaign).")
footer()
