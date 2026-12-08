"""Bangkok billboard campaign planner. Run with streamlit run app/app.py."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

APP = Path(__file__).resolve().parent
OUTPUT = APP.parent / "output"
st.set_page_config(page_title="Bangkok billboard planner", layout="wide")


@st.cache_data
def read_data():
    sites = pd.read_csv(OUTPUT / "05_model/recommendations.csv")
    features = pd.read_csv(OUTPUT / "03_features/site_features.csv")
    extra = ["location_camera_id", "heavy_share", "two_wheeler_share", "n_education", "n_hospital", "n_hotel"]
    sites = sites.merge(features[["site_id", *extra]], validate="one_to_one").set_index("site_id")
    hours = pd.read_csv(OUTPUT / "03_features/site_hourly_profile.csv")
    presets = pd.read_csv(APP / "data/campaign_shortlist.csv")
    stations = pd.read_csv(OUTPUT / "02_external/stations.csv")
    return sites, hours, presets, stations


sites, hours, presets, stations = read_data()
st.title("Bangkok billboard planner")
st.caption(f"25–31 August 2026 · {len(sites)} eligible sites · Bangkok local time")

view = st.radio("View", ["Map", "Campaign planner", "Site detail", "Insights"],
                horizontal=True, label_visibility="collapsed")


def site_detail(site_id):
    site = sites.loc[site_id]
    st.subheader(site.site_name)
    score, weekday, weekend = st.columns([1, 2, 2])
    score.metric("Default score / 100", f"{site.score:.1f}")
    weekday.markdown("**Best weekday hours**")
    weekday.write(site.best_hours_weekday)
    weekend.markdown("**Best weekend hours**")
    weekend.write(site.best_hours_weekend)
    st.caption("Hours are ordered by observed traffic index within the 06:00–18:59 window.")
    profile = hours.loc[hours.site_id.eq(site_id)]
    line = alt.Chart(profile).mark_line(point=True).encode(
        x=alt.X("hour:Q", title="Hour in Bangkok", axis=alt.Axis(format="02d", tickMinStep=1)),
        y=alt.Y("traffic_index:Q", title="Mean traffic index", scale=alt.Scale(zero=True)),
        color=alt.Color("day_type:N", title="Day type", scale=alt.Scale(
            domain=["weekday", "weekend"], range=["#087f80", "#b65725"])),
        tooltip=["day_type", "hour", alt.Tooltip("traffic_index", format=".2f"), "n_obs"],
    )
    st.altair_chart(line.properties(height=260), width="stretch")
    st.caption("An index of 1.0 is the camera’s usual count. Each point averages the available observations.")
    mix, nearby = st.columns(2)
    mix.markdown("**Vehicles in view**")
    mix.dataframe(pd.DataFrame({"Group": ["Cars", "Heavy vehicles", "Two-wheelers / people"],
                            "Share": [f"{v:.1%}" for v in [site.car_share, site.heavy_share, site.two_wheeler_share]]}),
              hide_index=True)
    nearby.markdown("**Places within 500 m**")
    nearby.write(f"{site.n_shop:.0f} shops · {site.n_restaurant:.0f} restaurants · {site.n_mall:.0f} malls")
    nearby.write(f"{site.n_office:.0f} offices · {site.n_education:.0f} education · {site.n_hospital:.0f} hospitals · {site.n_hotel:.0f} hotels")
    nearby.caption(f"Map pin and nearby places use camera {int(site.location_camera_id)}.")
    nearby.write(f"Nearest rail station: {site.nearest_station} ({site.dist_station_m:,.0f} m)")
    st.write(f"**Site type:** {site.site_type}")
    st.caption(f"Camera review: {site.camera_flags}. Default rank: {int(site['rank'])} of {len(sites)}. "
               f"Top ten in {site.top10_share:.1%} of the weight trials.")
    st.link_button("View this location on OpenStreetMap",
                   f"https://www.openstreetmap.org/?mlat={site.latitude}&mlon={site.longitude}#map=17/{site.latitude}/{site.longitude}")


def show_map():
    st.subheader("Explore Bangkok sites")
    st.write("Select a circle to see that site’s hours. Darker circles have higher default scores. Larger circles have more vehicles in view.")
    points = sites.reset_index()
    lon = [points.longitude.min() - .005, points.longitude.max() + .005]
    lat = [points.latitude.min() - .005, points.latitude.max() + .005]
    rails = stations.loc[stations.lon.between(*lon) & stations.lat.between(*lat)]
    x_scale = alt.Scale(domain=lon, nice=False, zero=False)
    y_scale = alt.Scale(domain=lat, nice=False, zero=False)
    background = alt.Chart(rails).mark_point(shape="diamond", size=26, color="#626e7b").encode(
        x=alt.X("lon:Q", scale=x_scale, title="Longitude (°E)"),
        y=alt.Y("lat:Q", scale=y_scale, title="Latitude (°N)"),
        tooltip=["station_en:N", "line:N"])
    pick = alt.selection_point(name="site_pick", fields=["site_id"], toggle=False, clear=False)
    dots = alt.Chart(points).mark_circle(stroke="white", strokeWidth=1, opacity=.88).encode(
        x=alt.X("longitude:Q", scale=x_scale, title="Longitude (°E)"),
        y=alt.Y("latitude:Q", scale=y_scale, title="Latitude (°N)"),
        size=alt.Size("traffic_level:Q", title="Vehicles in view", scale=alt.Scale(range=[40, 520])),
        color=alt.Color("score:Q", title="Score / 100", scale=alt.Scale(scheme="tealblues", domain=[0, 100])),
        tooltip=["site_name:N", alt.Tooltip("score:Q", format=".1f"),
                 alt.Tooltip("traffic_level:Q", title="Vehicles in view", format=".1f")],
    ).add_params(pick)
    chosen = st.altair_chart((background + dots).properties(height=440), key="site_map",
                             width="stretch", on_select="rerun", selection_mode="site_pick")
    st.caption("Diamonds mark rail stations. The map uses the coordinates saved with the project.")
    selection = chosen.selection.get("site_pick", [])
    if selection:
        site_detail(selection[0]["site_id"])


def planner():
    st.subheader("Shortlist campaign sites")
    st.write("Each campaign weights the same site factors differently. Scores run from 0 to 100.")
    campaign = st.selectbox("Campaign", [*presets.preset.unique(), "Custom weights"])
    if campaign == "Custom weights":
        st.caption("Weights are relative. The planner divides each weight by their total.")
        defaults = {"traffic": 40, "commercial": 30, "people": 20, "transit": 10, "car": 0}
        cols = st.columns(len(defaults))
        weights = {k: col.slider(k.capitalize(), 0, 100, value, key=f"weight_{k}")
                   for col, (k, value) in zip(cols, defaults.items())}
        if not sum(weights.values()):
            st.info("Give at least one factor a weight above zero to see a shortlist.")
            return
        scores = sites[list(weights)].mul(pd.Series(weights)).sum(axis=1) * 100 / sum(weights.values())
        table = sites.assign(score=scores).reset_index().sort_values(
            ["score", "site_id"], ascending=[False, True]).head(5).copy()
        table["rank"] = range(1, 6)
    else:
        table = presets.loc[presets.preset.eq(campaign)].sort_values("rank")
    table = table[["rank", "site_name", "score", "best_hours_weekday", "best_hours_weekend"]]
    table = table.rename(columns={"rank": "Rank", "site_name": "Site", "score": "Score",
                                  "best_hours_weekday": "Weekday hours", "best_hours_weekend": "Weekend hours"})
    st.dataframe(table, hide_index=True, column_config={"Score": st.column_config.NumberColumn(format="%.1f")})
    st.download_button("Download shortlist", table.round({"Score": 1}).to_csv(index=False),
                       "billboard_shortlist.csv", "text/csv")
    st.caption("Commercial activity uses nearby shops, restaurants and malls. The people factor uses nearby offices, schools, hospitals and hotels as a proxy for activity.")


def hourly_traffic_chart():
    hourly = pd.read_csv(OUTPUT / "03_features/hourly_features.csv",
                         usecols=["hour", "is_weekend", "traffic_index"])
    grouped = hourly.groupby(["hour", "is_weekend"]).traffic_index
    summary = grouped.agg(mean_index="mean", observations="count")
    summary["lower"] = grouped.quantile(.25)
    summary["upper"] = grouped.quantile(.75)
    summary = summary.reset_index()
    summary["day_type"] = summary.is_weekend.map({False: "Weekday", True: "Weekend"})
    summary["clock"] = summary.hour.map(lambda hour: f"{hour:02d}:00")

    st.subheader("Hourly traffic on weekdays and weekends")
    day = st.radio("Days to show", ["Both", "Weekday", "Weekend"], horizontal=True)
    if day != "Both":
        summary = summary.loc[summary.day_type.eq(day)]

    x = alt.X("hour:Q", title="Hour in Bangkok", scale=alt.Scale(domain=[6, 21], nice=False),
              axis=alt.Axis(values=list(range(6, 22)), format="02d"))
    color = alt.Color("day_type:N", title=None, scale=alt.Scale(
        domain=["Weekday", "Weekend"], range=["#22698a", "#bb5824"]),
        legend=alt.Legend(orient="top"))
    series = alt.Chart(summary).encode(x=x, color=color)
    band = series.mark_area(opacity=.13).encode(y=alt.Y("lower:Q", title="Traffic index"), y2="upper:Q")
    mean = series.mark_line(strokeWidth=2.5).encode(y=alt.Y("mean_index:Q", title="Traffic index"))
    points = series.mark_circle(size=60).encode(y="mean_index:Q", tooltip=[
        alt.Tooltip("clock:N", title="Local time"), alt.Tooltip("day_type:N", title="Days"),
        alt.Tooltip("mean_index:Q", title="Mean index", format=".2f"),
        alt.Tooltip("lower:Q", title="25th percentile", format=".2f"),
        alt.Tooltip("upper:Q", title="75th percentile", format=".2f"),
        alt.Tooltip("observations:Q", title="Camera-hours", format=",d")])
    night = alt.Chart(pd.DataFrame({"start": [18.5], "end": [21]})).mark_rect(
        color="#737b80", opacity=.08).encode(x="start:Q", x2="end:Q")
    reference = alt.Chart(pd.DataFrame({"baseline": [1]})).mark_rule(
        color="#737b80", strokeDash=[4, 4]).encode(y="baseline:Q")
    chart = alt.layer(night, band, reference, mean, points).properties(height=340)
    st.altair_chart(chart, width="stretch")
    st.caption("Each point averages the eligible camera-hours. The bands cover the middle 50% of observations. "
               "The dashed line marks each camera’s usual level (1.0). Detection falls after dark in the shaded hours from 19:00.")
    st.caption("Source: Step 3 camera-hour data · 25–31 August 2026.")


def insights():
    st.subheader("Traffic patterns and site types")
    figures = OUTPUT / "04_eda/figures"
    charts = {
        "Day of the week": figures / "02_day_of_week.png",
        "Peak hours": figures / "03_peak_hours.png",
        "Rain and traffic": figures / "04_rain.png",
        "Nearby places and traffic": figures / "05_pois_vs_traffic.png",
        "Weekend activity": figures / "06_weekend_ratio.png",
        "Site traffic map": figures / "07_site_traffic_map.png",
        "Vehicle mix by site": figures / "08_site_vehicle_mix.png",
        "Site clusters": OUTPUT / "05_model/figures/D_site_types.png",
    }
    title = st.selectbox("Chart", ["Hourly traffic", *charts])
    if title == "Hourly traffic":
        hourly_traffic_chart()
    else:
        st.image(str(charts[title]), width="stretch")
    with st.expander("Read the findings from this week"):
        report = (figures.parent / "findings.md").read_text()
        st.markdown(report.partition("\n")[2].strip())


if view == "Map":
    show_map()
elif view == "Campaign planner":
    planner()
elif view == "Site detail":
    names = sites.site_name.sort_values()
    selected = st.selectbox("Search for a site", names.index.tolist(), format_func=names.get)
    site_detail(selected)
else:
    insights()

st.divider()
st.caption("The score estimates potential exposure from one week of CCTV observations. Camera angles and missed detections affect counts. Billboard availability, actual impressions, ad costs and returns require separate evidence.")
