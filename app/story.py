"""The guided story: six chapters from the question to a campaign shortlist."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from common import (ACCENT, DEFAULT_WEIGHTS, FACTORS, GREY, INK, TYPE_COLORS, WEEKDAY, WEEKEND, chapter, chip,
                    footer, hex_to_rgb, hours_text, load, pct, so_what, type_color)

D = load()
sites, hourly, cams, clusters = D["sites"], D["hourly"], D["cameras"], D["clusters"]
PLOT = dict(template="plotly_white", font=dict(family="Inter, Segoe UI, sans-serif", size=13, color=INK),
            margin=dict(l=10, r=10, t=30, b=10), hoverlabel=dict(bgcolor="white"))


def bangkok_map(df, height=470, highlight=None):
    """Street basemap (CARTO, no key needed) with sites coloured by type and sized by traffic.
    highlight: optional DataFrame with site_id + rank, drawn as numbered rings."""
    d = df.copy()
    d["color"] = d.site_type.map(lambda t: hex_to_rgb(type_color(t)))
    d["radius"] = 90 + 22 * d.traffic_level.fillna(d.traffic_level.median())
    d["score_txt"] = d.score.round(1)
    d["traffic_txt"] = d.traffic_level.round(1)
    layers = [pdk.Layer("ScatterplotLayer", d, get_position=["longitude", "latitude"], get_fill_color="color",
                        get_radius="radius", pickable=True, stroked=True, get_line_color=[255, 255, 255],
                        line_width_min_pixels=1, opacity=0.85)]
    if highlight is not None:
        h = d.drop(columns="rank").merge(highlight[["site_id", "rank"]], on="site_id")
        h["label"] = h["rank"].map(lambda r: f"#{r}")
        layers += [pdk.Layer("ScatterplotLayer", h, get_position=["longitude", "latitude"], get_radius=330,
                             filled=False, stroked=True, get_line_color=hex_to_rgb(INK, 255), line_width_min_pixels=3),
                   pdk.Layer("TextLayer", h, get_position=["longitude", "latitude"], get_text="label", get_size=15,
                             get_color=[27, 36, 48], get_pixel_offset=[0, -24])]
    view = pdk.ViewState(latitude=13.755, longitude=100.535, zoom=11.2, pitch=0)
    tip = {"html": "<b>#{rank} {site_name}</b><br/>{site_type}<br/>Score {score_txt}/100 · "
                   "{traffic_txt} vehicles in view on average", "style": {"fontSize": "13px"}}
    st.pydeck_chart(pdk.Deck(layers=layers, initial_view_state=view, tooltip=tip, map_provider="carto",
                             map_style=pdk.map_styles.CARTO_LIGHT), height=height, width="stretch")


# ---------------------------------------------------------------- hero
st.markdown(f"""
<div class="hero">
  <h1>Where should a billboard go in Bangkok?<br/>And when should it play?</h1>
  <p>We turned one week of city traffic-camera images into vehicle counts, added shops, offices,
  rail stations and weather, and ranked every camera site for outdoor advertising.</p>
</div>
<div class="kpis">
  <div class="kpi"><b>100</b><span>BMA traffic cameras</span></div>
  <div class="kpi"><b>{D['n_images']:,}</b><span>images analysed with YOLO</span></div>
  <div class="kpi"><b>3</b><span>extra data sources: OpenStreetMap, Open-Meteo, Wikipedia</span></div>
  <div class="kpi"><b>{len(sites)}</b><span>sites ranked for billboards</span></div>
</div>""", unsafe_allow_html=True)
st.caption("Scroll down: six short chapters, from how Bangkok moves to a shortlist for your campaign.")

# ---------------------------------------------------------------- 1. rush hours
g = hourly.groupby(["is_weekend", "hour"]).traffic_index
prof = pd.DataFrame({"mean": g.mean(), "lo": g.quantile(.25), "hi": g.quantile(.75)}).reset_index()
wd, we = prof[~prof.is_weekend].set_index("hour"), prof[prof.is_weekend].set_index("hour")
day_wd = wd.loc[6:18, "mean"]
am_h = int(day_wd.loc[6:10].idxmax()); pm_h = int(day_wd.loc[14:18].idxmax()); we_h = int(we.loc[6:18, "mean"].idxmax())
we_drop = 1 - hourly[hourly.is_weekend].traffic_index.mean() / hourly[~hourly.is_weekend].traffic_index.mean()

chapter(1, "Bangkok has two rush hours, but weekends have just one",
        "Each camera's traffic is compared with its own usual level (1.0 = a normal hour for that camera), "
        "so busy and quiet roads can be read on the same scale.")
fig = go.Figure()
for df_, name, col in [(wd, "Weekday", WEEKDAY), (we, "Weekend", WEEKEND)]:
    fig.add_trace(go.Scatter(x=list(df_.index) + list(df_.index[::-1]), y=list(df_.hi) + list(df_.lo[::-1]),
                             fill="toself", fillcolor=col, opacity=.12, line=dict(width=0), hoverinfo="skip",
                             showlegend=False))
    fig.add_trace(go.Scatter(x=df_.index, y=df_["mean"], name=name, mode="lines+markers",
                             line=dict(color=col, width=3), marker=dict(size=7),
                             hovertemplate="%{x}:00 · %{y:.2f}× usual<extra>" + name + "</extra>"))
fig.add_vrect(x0=18.5, x1=21, fillcolor=GREY, opacity=.10, line_width=0,
              annotation_text="after dark", annotation_position="top left",
              annotation_font=dict(size=11, color="#5B6676"))
fig.add_hline(y=1, line_dash="dot", line_color=GREY)
for h, df_, col, txt in [(am_h, wd, WEEKDAY, "morning rush"), (pm_h, wd, WEEKDAY, "evening rush"),
                         (we_h, we, WEEKEND, "weekend midday")]:
    fig.add_annotation(x=h, y=df_.loc[h, "mean"], text=f"<b>{h:02d}:00</b> {txt}<br>{df_.loc[h, 'mean']:.2f}× usual",
                       showarrow=True, arrowhead=0, ay=-48, font=dict(color=col, size=12), bgcolor="white")
fig.update_layout(**PLOT, height=400, legend=dict(orientation="h", y=1.08, x=0),
                  xaxis=dict(title="Hour of day", tickmode="array", tickvals=list(range(6, 22)),
                             ticktext=[f"{h:02d}" for h in range(6, 22)], range=[5.7, 20.3]),
                  yaxis=dict(title="Traffic vs usual", ticksuffix="×", rangemode="tozero"))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
so_what(f"Weekday campaigns get the most eyes at <b>{am_h:02d}:00</b> and <b>{pm_h:02d}:00</b>. "
        f"Weekends are about <b>{we_drop:.0%} quieter</b> and peak once, around <b>{we_h:02d}:00</b>, "
        "so a digital billboard should change its schedule at the weekend.")

# ---------------------------------------------------------------- 2. every road its own rhythm
ok = cams[cams.view_quality.ne("poor") & cams.peak_hour.notna()]
peaks = ok.peak_hour.astype(int)
am_n, pm_n = int(peaks.between(6, 10).sum()), int(peaks.between(15, 19).sum())
chapter(2, "Every road has its own rhythm",
        "The busiest hour of each camera. Roads into the city fill up in the morning, roads out in the evening.")
c1, c2 = st.columns([1.5, 1])
with c1:
    counts = peaks.value_counts().reindex(range(6, 22), fill_value=0)
    colors = [WEEKDAY if h <= 10 else WEEKEND if 15 <= h <= 19 else GREY for h in counts.index]
    fig = go.Figure(go.Bar(x=counts.index, y=counts.values, marker_color=colors,
                           hovertemplate="%{y} cameras peak at %{x}:00<extra></extra>"))
    fig.update_layout(**PLOT, height=300, xaxis=dict(title="Busiest hour", tickvals=list(range(6, 22)),
                      ticktext=[f"{h:02d}" for h in range(6, 22)]), yaxis_title="Cameras", bargap=.25)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
with c2:
    st.markdown(f"""<div class="kpis" style="grid-template-columns:1fr 1fr">
      <div class="kpi"><b style="color:{WEEKDAY}">{am_n}</b><span>cameras peak in the morning</span></div>
      <div class="kpi"><b style="color:{WEEKEND}">{pm_n}</b><span>cameras peak in the afternoon or evening</span></div>
    </div>""", unsafe_allow_html=True)
    so_what("There is no single best time for the whole city. Book time slots <b>per billboard</b>; "
            "the planner below gives each site its own best hours.")

# ---------------------------------------------------------------- 3. three kinds of place
from scipy.stats import spearmanr  # noqa: E402
rho = spearmanr(sites.n_shop + sites.n_restaurant, sites.traffic_level).statistic
chapter(3, "Busy roads aren't where the shops are",
        f"Vehicle traffic and shopping activity barely move together (correlation {rho:.2f}). "
        "K-Means groups the sites into three kinds of place, each suited to different advertisers.")
m1, m2 = st.columns([1.55, 1])
with m1:
    bangkok_map(sites, height=480)
    st.caption("Circle size = average vehicles in view · colour = site type · hover for details.")
with m2:
    for r in clusters.sort_values("n_sites", ascending=False).itertuples():
        st.markdown(f"""<div class="card" style="margin-bottom:10px;border-left:5px solid {type_color(r.site_type)}">
          <div class="rank">{r.n_sites} sites</div><h4>{r.site_type}</h4>
          <div class="meta">Good for {r.campaign_fit}.</div></div>""", unsafe_allow_html=True)
so_what("Pick the <b>kind of place</b> before the exact site: shoppers and riders on commercial streets, "
        "drivers on commuter roads, office workers on weekday corridors.")

# ---------------------------------------------------------------- 4. top sites
robust = int((sites.top10_share >= .7).sum())
chapter(4, "The best sites, and they don't depend on our assumptions",
        "The Potential Score (0–100) combines traffic seen by the cameras (40%), nearby shops and food (30%), "
        "offices and schools (20%) and rail access (10%). We re-ranked the sites with 1,000 random weightings "
        "to check the result isn't an artefact of our choice.")
top = sites.head(5)
cols = st.columns(5)
for col, r in zip(cols, top.itertuples()):
    col.markdown(f"""<div class="card"><div class="rank">#{r.rank}</div><h4>{r.short}</h4>{chip(r.site_type)}
      <div class="score" style="margin-top:.5rem">{r.score:.0f}<span style="font-size:.9rem;color:#5B6676">/100</span></div>
      <div class="meta">Top 10 in <b>{pct(r.top10_share)}</b> of weightings<br/>
      Weekdays: {hours_text(r.best_hours_weekday)}<br/>Weekends: {hours_text(r.best_hours_weekend)}<br/>
      🚆 {r.nearest_station} ({r.dist_station_m:.0f} m)</div></div>""", unsafe_allow_html=True)

t10 = sites.head(10).iloc[::-1]
fig = go.Figure()
for k, w, col in [("traffic", .40, "#22698A"), ("commercial", .30, "#E07A2F"), ("people", .20, "#7B4FB8"),
                  ("transit", .10, "#3C9D5D")]:
    fig.add_trace(go.Bar(y=t10.short, x=100 * w * t10[k], orientation="h", name=f"{FACTORS[k]} ({w:.0%})",
                         marker_color=col, hovertemplate="%{x:.1f} points<extra>" + FACTORS[k] + "</extra>"))
fig.add_trace(go.Scatter(y=t10.short, x=t10.score + 2, mode="text", text=[f"{s:.0f}" for s in t10.score],
                         textposition="middle right", showlegend=False, hoverinfo="skip"))
fig.update_layout(**PLOT, barmode="stack", height=380, xaxis=dict(title="Potential Score", range=[0, 105]),
                  legend=dict(orientation="h", y=1.12, x=0, traceorder="normal"), title=dict(text="What makes up the top 10", x=0))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
so_what(f"<b>{robust} sites</b> stay in the top 10 under at least 70% of all weightings, mostly around "
        "Silom–Sathorn, Victory Monument and Pratunam. These are safe first choices whatever the brief.")

# ---------------------------------------------------------------- 5. planner
chapter(5, "Plan your campaign",
        "Choose a campaign type, or set your own weights, to get five sites and the hours to book.")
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
so_what("Each shortlist comes with its own time slots, so the same budget can follow the audience "
        "through the day.")

# ---------------------------------------------------------------- 6. how we know
rf = D["rf"]
n_poor = int(cams.view_quality.eq("poor").sum())
chapter(6, "How we know, and what we can't claim",
        "The full pipeline is in the project notebooks; here is the short version.")
st.markdown(f"""<div class="flow">
  <div><b>1 · DATA ENGINEERING</b>{D['n_images']:,} images → YOLO11l vehicle counts; duplicates, dark and broken frames removed</div>
  <div><b>2 · EXTERNAL DATA</b>OpenStreetMap places, Open-Meteo hourly rain, Wikipedia rail stations</div>
  <div><b>3 · INTEGRATION</b>camera × hour table, traffic vs usual, 100 cameras → {len(D['cameras'].site_id.unique())} sites</div>
  <div><b>4 · ANALYSIS</b>score + 1,000-weighting check, K-Means site types, Random Forest</div>
  <div><b>5 · THIS DASHBOARD</b>story, shortlist and site explorer</div>
</div>""", unsafe_allow_html=True)
with st.expander("Quality checks and limitations", expanded=False):
    st.markdown(f"""
* **Camera check.** All 100 camera views were reviewed; **{n_poor} cameras** see the road too far away or too hazily for YOLO and are left out of the site ranking.
* **Can traffic be predicted from a map?** A Random Forest using only time, weather and nearby places explains **{rf.rf_r2:.0%}** of hour-to-hour traffic at sites it never saw, barely more than the average daily rhythm (**{rf.baseline_r2:.0%}**). A site's rhythm has to be **measured**, which is what the cameras add.
* **One week only** (25–31 Aug 2026), 06:00–21:00. Each weekday is a single day.
* **Vehicles in view, not true flow.** Counts depend on each camera's angle; that is why time patterns compare each camera with itself.
* **YOLO limits.** Small rear-facing motorbikes in 352×288 images are often missed, and detection drops after dark.
* **Potential, not impressions.** No billboard locations, viewing angles, prices or passenger counts were available.
""")
footer()
