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

# ---------------------------------------------------------------- page styles (visual hierarchy)
st.markdown("""<style>
.pagehead{display:flex;justify-content:space-between;align-items:flex-end;gap:1rem;margin:.2rem 0 1rem;
  border-bottom:1px solid #E3E7EE;padding-bottom:.7rem}
.pagehead h1{font-size:1.55rem;margin:0;padding:0}
.pagehead .scope{font-size:.82rem;color:#6B7685;text-align:right;line-height:1.4}
.sec{font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#6B7685;margin:1.6rem 0 .6rem}
.top5{margin-bottom:.6rem;display:grid;grid-template-columns:1.25fr 1fr 1fr;grid-template-rows:auto auto;gap:12px}
.s1{grid-row:1 / span 2;background:linear-gradient(150deg,#13263A,#1F5F73);color:#fff;border-radius:16px;
  padding:1.4rem 1.5rem;box-shadow:0 8px 24px rgba(19,38,58,.25);position:relative}
.s1 .badge{display:inline-block;background:#E4572E;color:#fff;font-weight:800;font-size:.78rem;letter-spacing:.06em;
  padding:.25rem .6rem;border-radius:6px}
.s1 h2{color:#fff !important;font-size:2.1rem;margin:.6rem 0 .1rem;padding:0;line-height:1.1}
.s1 .type{font-size:.9rem;opacity:.8}
.s1 .big{font-size:4.2rem;font-weight:800;line-height:1;margin:1rem 0 .2rem}
.s1 .big small{font-size:1.3rem;font-weight:600;opacity:.7}
.s1 .bar{height:8px;background:rgba(255,255,255,.18);border-radius:4px;margin:.4rem 0 1rem}
.s1 .bar div{height:100%;background:#E4572E;border-radius:4px}
.s1 .row{font-size:.85rem;margin-top:.55rem;opacity:.95}
.s1 .lbl{display:inline-block;width:78px;opacity:.7;font-size:.75rem;text-transform:uppercase;letter-spacing:.05em}
.sN{background:#fff;border:1px solid #E3E7EE;border-radius:14px;padding:.9rem 1rem;display:flex;flex-direction:column}
.sN .hdr{display:flex;justify-content:space-between;align-items:baseline}
.sN .rk{font-size:1.5rem;font-weight:800;color:#C3CAD5}
.sN .sc{font-size:1.6rem;font-weight:800;color:#1B2430}
.sN .sc small{font-size:.8rem;color:#8A94A6;font-weight:600}
.sN h4{margin:.1rem 0 .1rem;font-size:1.02rem;line-height:1.25}
.sN .sub{font-size:.78rem;color:#6B7685;margin-bottom:.4rem}
.sN .row{font-size:.8rem;margin-top:.3rem}
.sN .lbl{display:inline-block;width:62px;color:#8A94A6;font-size:.7rem;text-transform:uppercase;letter-spacing:.04em}
.t{display:inline-block;border-radius:5px;padding:.08rem .38rem;margin:0 .15rem .15rem 0;font-weight:700;font-size:.78rem}
.t.wd{background:#E3EFF5;color:#22698A}.t.we{background:#FBE9E2;color:#C2552B}
.s1 .t.wd{background:rgba(255,255,255,.16);color:#fff}.s1 .t.we{background:rgba(228,87,46,.85);color:#fff}
.rb{display:inline-block;align-self:flex-start;font-size:.72rem;font-weight:700;border-radius:20px;padding:.1rem .5rem}
.rb.hi{background:#DDF1E4;color:#23733F}.rb.mid{background:#FFF1D6;color:#8A5A00}
.s1 .rb.hi{background:#3C9D5D;color:#fff}
.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.num{border-radius:14px;padding:1rem 1.1rem;background:#F4F6F9;border-left:5px solid #22698A}
.num .k{font-size:.72rem;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:#6B7685}
.num .v{font-size:2.3rem;font-weight:800;line-height:1.1;margin:.25rem 0 .2rem;color:#13263A}
.num .h{font-weight:700;font-size:.98rem;color:#1B2430}
.num .d{font-size:.8rem;color:#6B7685;margin-top:.2rem;line-height:1.4}
.num.key{background:#FFF4EE;border-left-color:#E4572E}.num.key .v{color:#E4572E}
.num.muted{border-left-color:#B8C1CE}.num.muted .v{color:#5B6676}
@media (max-width:900px){.top5{grid-template-columns:1fr}.s1{grid-row:auto}.nums{grid-template-columns:1fr}}
</style>""", unsafe_allow_html=True)


def tags(s: str, cls: str) -> str:
    return "".join(f'<span class="t {cls}">{x}</span>' for x in hours_text(s).split(" · "))


def robust_badge(share: float) -> str:
    cls = "hi" if share >= .7 else "mid"
    return f'<span class="rb {cls}">Top 10 in {pct(share)} of tests</span>'


# ---------------------------------------------------------------- header (one line, low weight)
st.markdown(f"""<div class="pagehead"><h1>Where and when to put a billboard in Bangkok</h1>
<div class="scope">{D['n_images']:,} CCTV images · 100 cameras · 25–31 Aug 2026<br/>
YOLO counts + OpenStreetMap, Open-Meteo, Wikipedia · {len(sites)} sites ranked</div></div>""",
            unsafe_allow_html=True)

# ---------------------------------------------------------------- 1. the answer: top 5
st.markdown('<div class="sec">The answer · top 5 billboard sites</div>', unsafe_allow_html=True)
t5 = sites.head(5)
r = t5.iloc[0]
first = f"""<div class="s1"><span class="badge">#1 BEST SITE</span><h2>{r.short}</h2>
  <div class="type">{r.site_type} · good for {r.campaign_fit.split(" (")[0]}</div>
  <div class="big">{r.score:.0f}<small> / 100</small></div>
  <div class="bar"><div style="width:{r.score:.0f}%"></div></div>
  {robust_badge(r.top10_share)}
  <div class="row"><span class="lbl">Weekdays</span>{tags(r.best_hours_weekday, "wd")}</div>
  <div class="row"><span class="lbl">Weekends</span>{tags(r.best_hours_weekend, "we")}</div>
  <div class="row"><span class="lbl">Rail</span>🚆 {r.nearest_station} · {r.dist_station_m:.0f} m</div></div>"""
others = "".join(f"""<div class="sN"><div class="hdr"><span class="rk">#{x.rank}</span>
  <span class="sc">{x.score:.0f}<small>/100</small></span></div><h4>{x.short}</h4>
  <div class="sub">{x.site_type}</div>{robust_badge(x.top10_share)}
  <div class="row"><span class="lbl">Weekdays</span>{tags(x.best_hours_weekday, "wd")}</div>
  <div class="row"><span class="lbl">Weekends</span>{tags(x.best_hours_weekend, "we")}</div></div>"""
                 for x in t5.iloc[1:].itertuples())
st.markdown(f'<div class="top5">{first}{others}</div>', unsafe_allow_html=True)
st.caption("Score = traffic 40% · shops & food 30% · offices & schools 20% · rail 10%. "
           "“Top 10 in X% of tests” = how often the site stays top 10 when the weights are changed at random (1,000 tests). "
           "Best hours = the 3 busiest hours at that site, 06:00–18:59.")

# ---------------------------------------------------------------- 2. key numbers
st.markdown('<div class="sec">What we found</div>', unsafe_allow_html=True)
NUMS = [
    ("key", "When", f"{am_h:02d}:00 · {pm_h:02d}:00", "Two weekday rush hours",
     f"Weekends: {we_drop:.0%} quieter, one peak at {we_h:02d}:00."),
    ("key", "Where", f"{len(robust)} sites", "Stay top 10 whatever the weights",
     f"Top 10 in at least 70% of 1,000 random weightings."),
    ("", "Per site", f"{am_n} vs {pm_n}", "Morning vs evening-peak cameras",
     "No single citywide slot: book hours per billboard."),
    ("", "Who", f"{len(clusters)} site types", "Match the campaign to the place",
     f"Traffic and shops barely overlap (ρ = {rho:.2f})."),
    ("muted", "Rain", f"{rain_ti / dry_ti - 1:+.1%}", "Rain doesn't change the plan",
     f"Traffic {rain_ti:.2f}× vs {dry_ti:.2f}× usual at the same camera and hour."),
    ("muted", "Why cameras", f"{rf.rf_r2:.0%} vs {rf.baseline_r2:.0%}", "A map can't predict traffic",
     "Model on map + weather barely beats the daily rhythm. It must be measured."),
]
st.markdown('<div class="nums">' + "".join(
    f'<div class="num {c}"><div class="k">{k}</div><div class="v">{v}</div><div class="h">{h_}</div>'
    f'<div class="d">{d}</div></div>' for c, k, v, h_, d in NUMS) + "</div>", unsafe_allow_html=True)


def panel(num: int, title: str):
    st.markdown(f'<div class="ptitle"><span>{num}</span>{title}</div>', unsafe_allow_html=True)


st.markdown('<div class="sec">The evidence</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- row 1: where (top 10) + where on the map
c1, c2 = st.columns(2, gap="large")
with c1:
    panel(1, "The top sites win on traffic and shops together")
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
                             marker_color=col, marker_opacity=[1 if rk <= 5 else .35 for rk in t10["rank"]], hovertemplate="%{customdata}: %{x:.1f} points<extra>" + FACTORS[k] + "</extra>"))
    fig.add_trace(go.Scatter(y=t10.label, x=t10.score + 1.5, mode="text",
                             text=[f"{s:.0f} · {pct(t)}" for s, t in zip(t10.score, t10.top10_share)],
                             textposition="middle right", showlegend=False, hoverinfo="skip"))
    fig.update_layout(**PLOT, barmode="stack", height=380, showlegend=False,
                      xaxis=dict(title="Potential Score", range=[0, 128], tickvals=[0, 25, 50, 75, 100]))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption("Label = score · share of 1,000 random weightings in which the site stays top 10.")
with c2:
    panel(2, "Three kinds of place, each for a different campaign")
    bangkok_map(sites, height=360)
    chips = " ".join(f'<span class="chip" style="background:{type_color(r.site_type)}">{r.site_type} · '
                     f'{r.n_sites}</span>' for r in clusters.sort_values("n_sites", ascending=False).itertuples())
    st.markdown(chips, unsafe_allow_html=True)
    st.caption("Circle size = average vehicles in view. Hover a circle for its score.")

# ---------------------------------------------------------------- row 2: when
c1, c2 = st.columns([1.35, 1], gap="large")
with c1:
    panel(3, f"Weekdays peak at {am_h:02d}:00 and {pm_h:02d}:00; weekends once, at {we_h:02d}:00")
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
    panel(4, "Roads peak at different hours")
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
    panel(5, "Rain barely changes traffic")
    fig = go.Figure()
    for lab, vals, col in [("Dry", [dry_ti, dry_tw], "#9DB4C8"), ("Raining", [rain_ti, rain_tw], "#22698A")]:
        fig.add_trace(go.Bar(x=["Traffic vs usual", "Two-wheeler share"], y=vals, name=lab, marker_color=col,
                             text=[f"{v:.3f}" if i == 0 else f"{v:.0%}" for i, v in enumerate(vals)], textposition="outside"))
    fig.update_layout(**PLOT, height=300, barmode="group", legend=dict(orientation="h", y=1.12, x=0),
                      yaxis=dict(range=[0, max(dry_ti, rain_ti) * 1.25], showticklabels=False))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption(f"{len(rain):,} rainy camera-hours (at least 1 mm/h), each compared with dry hours at the same camera, hour and day type.")
with c2:
    panel(6, "Without cameras, traffic can't be predicted")
    fig = go.Figure(go.Bar(y=["Daily rhythm only", "Random Forest<br>(map + time + weather)"],
                           x=[rf.baseline_r2, rf.rf_r2], orientation="h", marker_color=[GREY, "#E4572E"],
                           text=[f"{rf.baseline_r2:.0%}", f"{rf.rf_r2:.0%}"], textposition="outside"))
    fig.update_layout(**PLOT, height=300, xaxis=dict(title="Traffic variation explained (R²)",
                      range=[0, .5], tickformat=".0%"))
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.caption("Tested on sites the model never saw (GroupKFold by site).")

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
