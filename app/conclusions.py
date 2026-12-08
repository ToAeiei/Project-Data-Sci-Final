"""Main dashboard page: our conclusions first, then the chart that backs each one."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import spearmanr

from common import (FACTORS, GREY, PLOT, WEEKDAY, WEEKEND, bangkok_map, chip, footer, hours_text, load, pct,
                    type_color)

D = load()
sites, hourly, cams, clusters, rf = D["sites"], D["hourly"], D["cameras"], D["clusters"], D["rf"]
CFG = {"displayModeBar": False}

# ---------------------------------------------------------------- numbers behind every conclusion
g = hourly.groupby(["is_weekend", "hour"]).traffic_index
prof = pd.DataFrame({"mean": g.mean(), "lo": g.quantile(.25), "hi": g.quantile(.75)}).reset_index()
wd, we = prof[~prof.is_weekend].set_index("hour"), prof[prof.is_weekend].set_index("hour")
am_h = int(wd.loc[6:10, "mean"].idxmax()); pm_h = int(wd.loc[14:18, "mean"].idxmax())
we_h = int(we.loc[6:18, "mean"].idxmax())
we_drop = 1 - hourly[hourly.is_weekend].traffic_index.mean() / hourly[~hourly.is_weekend].traffic_index.mean()

ok = cams[cams.view_quality.ne("poor") & cams.peak_hour.notna()]
peaks = ok.peak_hour.astype(int)
am_n, pm_n = int(peaks.between(6, 10).sum()), int(peaks.between(15, 19).sum())

rho = spearmanr(sites.n_shop + sites.n_restaurant, sites.traffic_level).statistic
robust = sites[sites.top10_share >= .7]

# rain: each rainy camera-hour vs dry hours at the same camera, hour and day type (as in notebook 04)
h = hourly[hourly.weather_missing.eq(False) & hourly.traffic_index.notna()]
key = ["camera_id", "hour", "is_weekend"]
dry_m = (h[h.is_raining.eq(False)].groupby(key)[["traffic_index", "two_wheeler_share"]].mean()
         .add_suffix("_dry").reset_index())
rain = h[h.is_raining.eq(True)].merge(dry_m, on=key)
rain_ti, dry_ti = rain.traffic_index.mean(), rain.traffic_index_dry.mean()
rain_tw, dry_tw = rain.two_wheeler_share.mean(), rain.two_wheeler_share_dry.mean()

# ---------------------------------------------------------------- header
st.markdown(f"""
<div class="hero" style="padding:1.3rem 1.6rem">
  <h1 style="font-size:1.7rem">Bangkok Billboard Intelligence: what we found</h1>
  <p>{D['n_images']:,} images from 100 BMA traffic cameras (25–31 Aug 2026, 06:00–21:00), counted with YOLO
  and combined with OpenStreetMap, Open-Meteo and Wikipedia. {len(sites)} sites ranked.</p>
</div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- conclusions
st.markdown("### Our conclusions")
CONCLUSIONS = [
    ("Where", f"{len(robust)} sites are safe picks",
     f"{sites.iloc[0].short} ranks #1 ({sites.iloc[0].score:.0f}/100). {len(robust)} sites stay in the top 10 "
     "under at least 70% of 1,000 random weightings."),
    ("When", f"Weekdays {am_h:02d}:00 and {pm_h:02d}:00",
     f"Two rush hours on weekdays. Weekends are {we_drop:.0%} quieter and peak once, around {we_h:02d}:00."),
    ("Per site", "Each board needs its own hours",
     f"{am_n} cameras peak in the morning and {pm_n} in the afternoon or evening. No single citywide slot."),
    ("Who", "Match the campaign to the kind of place",
     f"Traffic and shops barely overlap (ρ = {rho:.2f}). K-Means finds {len(clusters)} site types, "
     "each suited to different advertisers."),
    ("Rain", "Rain doesn't change the plan",
     f"Same camera, hour and day type: traffic {rain_ti:.2f}× usual when raining vs {dry_ti:.2f}× when dry; "
     f"two-wheeler share {rain_tw:.0%} vs {dry_tw:.0%}."),
    ("Why cameras", "Traffic can't be guessed from a map",
     f"A Random Forest using only map, time and weather explains {rf.rf_r2:.0%} of traffic at unseen sites, "
     f"barely above the daily rhythm alone ({rf.baseline_r2:.0%}). It has to be measured."),
]
cards = "".join(f"""<div class="concl"><div class="tag">{i}. {tag}</div><h4>{head}</h4><p>{body}</p></div>"""
                for i, (tag, head, body) in enumerate(CONCLUSIONS, 1))
st.markdown(f'<div class="concl-grid">{cards}</div>', unsafe_allow_html=True)


def panel(num: int, title: str):
    st.markdown(f'<div class="ptitle"><span>{num}</span>{title}</div>', unsafe_allow_html=True)


st.markdown("### The evidence")

# ---------------------------------------------------------------- row 1: where (top 10) + where on the map
c1, c2 = st.columns(2, gap="large")
with c1:
    panel(1, "Top 10 sites and what makes up their score")
    t10 = sites.head(10).iloc[::-1].copy()
    t10["label"] = t10.short.str.replace(r"\s+On\s+.*$", "", regex=True)   # "Soi X On Y Road" -> "Soi X"
    FAC = [("traffic", .40, "#22698A"), ("commercial", .30, "#E07A2F"), ("people", .20, "#7B4FB8"),
           ("transit", .10, "#3C9D5D")]
    st.markdown(" ".join(f'<span style="white-space:nowrap;margin-right:12px;font-size:.85rem">'
                         f'<span style="display:inline-block;width:11px;height:11px;background:{c};border-radius:2px;'
                         f'margin-right:5px"></span>{FACTORS[k]} {w:.0%}</span>' for k, w, c in FAC),
                unsafe_allow_html=True)
    fig = go.Figure()
    for k, w, col in FAC:
        fig.add_trace(go.Bar(y=t10.label, customdata=t10.short, x=100 * w * t10[k], orientation="h", name=f"{FACTORS[k]} {w:.0%}",
                             marker_color=col, hovertemplate="%{customdata}: %{x:.1f} points<extra>" + FACTORS[k] + "</extra>"))
    fig.add_trace(go.Scatter(y=t10.label, x=t10.score + 1.5, mode="text",
                             text=[f"{s:.0f} · {pct(t)}" for s, t in zip(t10.score, t10.top10_share)],
                             textposition="middle right", showlegend=False, hoverinfo="skip"))
    fig.update_layout(**PLOT, barmode="stack", height=380, showlegend=False,
                      xaxis=dict(title="Potential Score", range=[0, 128], tickvals=[0, 25, 50, 75, 100]))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption("Label = score · share of 1,000 random weightings in which the site stays top 10.")
with c2:
    panel(4, "Three kinds of place across the city")
    bangkok_map(sites, height=360)
    chips = " ".join(f'<span class="chip" style="background:{type_color(r.site_type)}">{r.site_type} · '
                     f'{r.n_sites}</span>' for r in clusters.sort_values("n_sites", ascending=False).itertuples())
    st.markdown(chips, unsafe_allow_html=True)
    st.caption("Circle size = average vehicles in view. Hover a circle for its score.")

# ---------------------------------------------------------------- row 2: when
c1, c2 = st.columns([1.35, 1], gap="large")
with c1:
    panel(2, "Weekdays have two rush hours, weekends one")
    fig = go.Figure()
    for df_, name, col in [(wd, "Weekday", WEEKDAY), (we, "Weekend", WEEKEND)]:
        fig.add_trace(go.Scatter(x=list(df_.index) + list(df_.index[::-1]), y=list(df_.hi) + list(df_.lo[::-1]),
                                 fill="toself", fillcolor=col, opacity=.12, line=dict(width=0),
                                 hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=df_.index, y=df_["mean"], name=name, mode="lines+markers",
                                 line=dict(color=col, width=3), marker=dict(size=6),
                                 hovertemplate="%{x}:00 · %{y:.2f}× usual<extra>" + name + "</extra>"))
    fig.add_hline(y=1, line_dash="dot", line_color=GREY)
    for hh, df_, col in [(am_h, wd, WEEKDAY), (pm_h, wd, WEEKDAY), (we_h, we, WEEKEND)]:
        fig.add_annotation(x=hh, y=df_.loc[hh, "mean"], text=f"<b>{hh:02d}:00</b>", showarrow=True, arrowhead=0,
                           ay=-30, font=dict(color=col, size=12), bgcolor="white")
    fig.update_layout(**PLOT, height=330, legend=dict(orientation="h", y=1.1, x=0),
                      xaxis=dict(title="Hour of day", tickvals=list(range(6, 21)),
                                 ticktext=[f"{x:02d}" for x in range(6, 21)], range=[5.7, 20.3]),
                      yaxis=dict(title="Traffic vs usual", ticksuffix="×", rangemode="tozero"))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption("1.0× = a normal hour for that camera. Band = middle half of cameras.")
with c2:
    panel(3, "Each camera's busiest hour")
    counts = peaks.value_counts().reindex(range(6, 21), fill_value=0)
    colors = [WEEKDAY if x <= 10 else WEEKEND if 15 <= x <= 19 else GREY for x in counts.index]
    fig = go.Figure(go.Bar(x=counts.index, y=counts.values, marker_color=colors,
                           hovertemplate="%{y} cameras peak at %{x}:00<extra></extra>"))
    fig.update_layout(**PLOT, height=330, bargap=.25, yaxis_title="Cameras",
                      xaxis=dict(title="Busiest hour", tickvals=list(range(6, 21, 2)),
                                 ticktext=[f"{x:02d}" for x in range(6, 21, 2)]))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption(f"Blue = morning peak ({am_n} cameras) · orange = afternoon/evening peak ({pm_n}).")

# ---------------------------------------------------------------- row 3: rain + prediction
c1, c2 = st.columns(2, gap="large")
with c1:
    panel(5, "Rainy vs dry hours at the same camera and time")
    fig = go.Figure()
    for lab, vals, col in [("Dry", [dry_ti, dry_tw], "#9DB4C8"), ("Raining", [rain_ti, rain_tw], "#22698A")]:
        fig.add_trace(go.Bar(x=["Traffic vs usual", "Two-wheeler share"], y=vals, name=lab, marker_color=col,
                             text=[f"{v:.3f}" if i == 0 else f"{v:.0%}" for i, v in enumerate(vals)], textposition="outside"))
    fig.update_layout(**PLOT, height=300, barmode="group", legend=dict(orientation="h", y=1.12, x=0),
                      yaxis=dict(range=[0, max(dry_ti, rain_ti) * 1.25], showticklabels=False))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption(f"{len(rain):,} rainy camera-hours (at least 1 mm/h), each compared with dry hours at the same camera, hour and day type.")
with c2:
    panel(6, "Can a model predict traffic without cameras?")
    fig = go.Figure(go.Bar(y=["Daily rhythm only", "Random Forest<br>(map + time + weather)"],
                           x=[rf.baseline_r2, rf.rf_r2], orientation="h", marker_color=[GREY, "#E4572E"],
                           text=[f"{rf.baseline_r2:.0%}", f"{rf.rf_r2:.0%}"], textposition="outside"))
    fig.update_layout(**PLOT, height=300, xaxis=dict(title="Traffic variation explained (R²)",
                      range=[0, .5], tickformat=".0%"))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption("Tested on sites the model never saw (GroupKFold by site).")

# ---------------------------------------------------------------- top 5 detail + method
st.markdown("### Top 5 sites and when to book them")
cols = st.columns(5)
for col, r in zip(cols, sites.head(5).itertuples()):
    col.markdown(f"""<div class="card"><div class="rank">#{r.rank} · {r.score:.0f}/100</div><h4>{r.short}</h4>
      {chip(r.site_type)}<div class="meta" style="margin-top:.4rem">Weekdays {hours_text(r.best_hours_weekday)}<br/>
      Weekends {hours_text(r.best_hours_weekend)}<br/>🚆 {r.nearest_station} ({r.dist_station_m:.0f} m)</div></div>""",
                 unsafe_allow_html=True)
st.caption("Use **Campaign planner** for a shortlist by campaign type, or **Explore a site** for any single site.")

n_poor = int(cams.view_quality.eq("poor").sum())
with st.expander("Method and limitations"):
    st.markdown(f"""
* **Pipeline.** YOLO11l vehicle counts → cleaned camera × hour table → OpenStreetMap places within 500 m, Open-Meteo rain, Wikipedia rail stations → Potential Score (traffic 40%, shops & food 30%, offices & schools 20%, rail 10%), 1,000-weighting robustness check, K-Means site types, Random Forest.
* **Camera check.** All 100 views reviewed; {n_poor} poor views are left out of the ranking.
* **One week only**, 06:00–21:00; each weekday is a single day. Rain comparison shows association, not cause.
* **Vehicles in view, not true flow.** Counts depend on camera angle, so time patterns compare each camera with itself.
* **Potential, not impressions.** No billboard locations, prices or passenger counts were available.
""")
footer()
