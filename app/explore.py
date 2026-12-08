"""Explore one site in detail."""
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from common import (ACCENT, GREY, INK, WEEKDAY, WEEKEND, chip, footer, hex_to_rgb, hours_text, load,
                    pct, type_color)

D = load()
sites, profile, stations = D["sites"], D["profile"], D["stations"]
PLOT = dict(template="plotly_white", font=dict(family="Inter, Segoe UI, sans-serif", size=13, color=INK),
            margin=dict(l=10, r=10, t=30, b=10))

st.title("Explore a site")
st.caption("Every ranked site, with its traffic rhythm, audience and surroundings.")
labels = {r.site_id: f"#{r.rank}  {r.site_name}" for r in sites.itertuples()}
default = st.query_params.get("site")
ids = list(labels)
idx = ids.index(int(default)) if default and default.isdigit() and int(default) in ids else 0
site_id = st.selectbox("Site", ids, index=idx, format_func=labels.get, key="site_pick")
st.query_params["site"] = str(site_id)
s = sites.set_index("site_id").loc[site_id]
median = sites.median(numeric_only=True)

st.markdown(f"<h2 style='margin-bottom:.2rem'>{s.site_name}</h2>{chip(s.site_type)}"
            f"<p style='color:#5B6676;margin-top:.5rem'>Good for {s.campaign_fit}.</p>", unsafe_allow_html=True)
st.markdown(f"""<div class="kpis">
  <div class="kpi"><span>Potential Score</span><b>{s.score:.1f}<span style="font-size:1rem">/100</span></b><span>rank #{int(s['rank'])} of {len(sites)}</span></div>
  <div class="kpi"><span>Robustness</span><b>{pct(s.top10_share)}</b><span>of 1,000 weightings put it in the top 10</span></div>
  <div class="kpi"><span>Vehicles in view</span><b>{s.traffic_level:.1f}</b><span>median site: {median.traffic_level:.1f}</span></div>
  <div class="kpi"><span>Nearest rail station</span><b>{s.dist_station_m:.0f} m</b><span>{s.nearest_station}</span></div>
</div>""", unsafe_allow_html=True)

st.markdown(f"""<div class="kpis" style="grid-template-columns:1fr 1fr">
  <div class="kpi"><span>Best weekday hours</span><b style="font-size:1.4rem">{hours_text(s.best_hours_weekday)}</b></div>
  <div class="kpi"><span>Best weekend hours</span><b style="font-size:1.4rem">{hours_text(s.best_hours_weekend)}</b></div>
</div>""", unsafe_allow_html=True)

c1, c2 = st.columns([1.6, 1])
with c1:
    p = profile[profile.site_id.eq(site_id)]
    fig = go.Figure()
    for day, col in [("weekday", WEEKDAY), ("weekend", WEEKEND)]:
        q = p[p.day_type.eq(day)].sort_values("hour")
        fig.add_trace(go.Scatter(x=q.hour, y=q.traffic_index, name=day.title(), mode="lines+markers",
                                 line=dict(color=col, width=3),
                                 hovertemplate="%{x}:00 · %{y:.2f}× usual<extra>" + day + "</extra>"))
    fig.add_vrect(x0=18.5, x1=21, fillcolor=GREY, opacity=.10, line_width=0)
    fig.add_hline(y=1, line_dash="dot", line_color=GREY)
    fig.update_layout(**PLOT, height=330, title=dict(text="Traffic through the day (1.0 = usual)", x=0),
                      legend=dict(orientation="h", y=1.12, x=.55),
                      xaxis=dict(tickvals=list(range(6, 21)), ticktext=[f"{h:02d}" for h in range(6, 21)],
                                 title="Hour", range=[5.7, 20.3]), yaxis=dict(ticksuffix="×", rangemode="tozero"))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
with c2:
    mix = {"Cars": s.car_share, "Two-wheelers / people": s.two_wheeler_share, "Buses & trucks": s.heavy_share}
    fig = go.Figure(go.Pie(labels=list(mix), values=list(mix.values()), hole=.6, sort=False,
                           marker=dict(colors=["#2F6FB0", "#E07A2F", "#8A94A6"]), textinfo="percent"))
    fig.update_layout(**PLOT, height=330, title=dict(text="Who is on the road", x=0),
                      legend=dict(orientation="h", y=-.1))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

c3, c4 = st.columns([1, 1])
with c3:
    places = {"Shops": "n_shop", "Restaurants & cafés": "n_restaurant", "Malls": "n_mall", "Offices": "n_office",
              "Schools": "n_education", "Hospitals": "n_hospital", "Hotels": "n_hotel"}
    vals = [s[c] for c in places.values()]
    meds = [median[c] for c in places.values()]
    fig = go.Figure([go.Bar(y=list(places), x=vals, orientation="h", name="This site", marker_color=ACCENT),
                     go.Scatter(y=list(places), x=meds, mode="markers", name="Median site",
                                marker=dict(symbol="line-ns", size=16, line=dict(width=3, color=INK)))])
    fig.update_layout(**PLOT, height=330, title=dict(text="Places within 500 m", x=0),
                      yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=1.12, x=.45))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
with c4:
    here = sites[sites.site_id.eq(site_id)].assign(color=[hex_to_rgb(type_color(s.site_type), 230)])
    near = stations.assign(color=[[27, 36, 48, 200]] * len(stations))
    deck = pdk.Deck(
        layers=[pdk.Layer("ScatterplotLayer", near, get_position=["lon", "lat"], get_fill_color="color",
                          get_radius=45, pickable=True),
                pdk.Layer("ScatterplotLayer", here, get_position=["longitude", "latitude"], get_fill_color="color",
                          get_radius=500, opacity=.25),
                pdk.Layer("ScatterplotLayer", here, get_position=["longitude", "latitude"], get_fill_color="color",
                          get_radius=70, stroked=True, get_line_color=[255, 255, 255], line_width_min_pixels=2)],
        initial_view_state=pdk.ViewState(latitude=float(s.latitude), longitude=float(s.longitude), zoom=14),
        tooltip={"text": "{station_en} ({line})"}, map_provider="carto", map_style=pdk.map_styles.CARTO_LIGHT)
    st.markdown("**Location** · shaded circle = 500 m · dark dots = rail stations")
    st.pydeck_chart(deck, height=290, width="stretch")

with st.expander("Data behind this site"):
    st.markdown(f"* Cameras: **{s.camera_ids}** (flags: {s.camera_flags if isinstance(s.camera_flags, str) and s.camera_flags else 'none'})\n"
                f"* Weekend traffic is **{s.weekend_ratio:.0%}** of weekday traffic; car share **{s.car_share:.0%}**.\n"
                f"* Rank range across 1,000 random weightings: **#{int(s.rank_p10)}–#{int(s.rank_p90)}** (10th–90th percentile).")
footer()
