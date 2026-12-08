"""Interactive charts for the Bangkok traffic study, using the saved project tables."""
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

OUTPUT = Path(__file__).resolve().parents[1] / "output"
FEATURES = OUTPUT / "03_features"
BLUE = "#22698a"
ORANGE = "#bb5824"
GREY = "#82909c"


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

    hour_scale = alt.Scale(domain=[6, 21], nice=False, zero=False)
    x = alt.X("hour:Q", title="Hour in Bangkok", scale=hour_scale,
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
        color="#737b80", opacity=.08).encode(x=alt.X("start:Q", scale=hour_scale), x2="end:Q")
    # The shading must share the 06-21 hour scale; without it the axis started at 0.
    reference = alt.Chart(pd.DataFrame({"baseline": [1]})).mark_rule(
        color="#737b80", strokeDash=[4, 4]).encode(y="baseline:Q")
    chart = alt.layer(night, band, reference, mean, points).properties(height=340)
    st.altair_chart(chart, width="stretch")
    st.caption("Each point averages the eligible camera-hours. The bands cover the middle 50% of observations. "
               "The dashed line marks each camera’s usual level (1.0). Detection falls after dark in the shaded hours from 19:00.")
    st.caption("Source: Step 3 camera-hour data · 25–31 August 2026.")


def eligible_sites():
    return pd.read_csv(FEATURES / "site_features.csv").dropna(subset=["traffic_level"])


def day_of_week():
    hours = pd.read_csv(FEATURES / "hourly_features.csv", usecols=["date", "day_name", "is_weekend", "traffic_index"])
    days = hours.groupby(["date", "day_name", "is_weekend"]).traffic_index.agg(
        mean_index="mean", observations="size").reset_index()
    days["label"] = days.day_name.str[:3] + " " + days.date.str[-2:]
    days["day_type"] = days.is_weekend.map({False: "Weekday", True: "Weekend"})
    bars = alt.Chart(days).mark_bar().encode(
        x=alt.X("label:N", title="August 2026", sort=days.label.tolist()),
        y=alt.Y("mean_index:Q", title="Mean traffic index"),
        color=alt.Color("day_type:N", title=None, scale=alt.Scale(domain=["Weekday", "Weekend"], range=[BLUE, ORANGE])),
        tooltip=[alt.Tooltip("date:N", title="Date"), alt.Tooltip("mean_index:Q", title="Traffic index", format=".3f"),
                 alt.Tooltip("observations:Q", title="Camera-hours", format=",d")])
    reference = alt.Chart(pd.DataFrame({"level": [1]})).mark_rule(strokeDash=[4, 4], color=GREY).encode(y="level:Q")
    st.altair_chart((bars + reference).properties(height=300), width="stretch")
    st.caption("Each bar covers one observed date. The dashed line marks the usual traffic level.")


def peak_hours():
    cameras = pd.read_csv(FEATURES / "camera_features.csv", usecols=["peak_hour"])
    counts = cameras.peak_hour.dropna().astype(int).value_counts().reindex(range(6, 22), fill_value=0)
    data = counts.rename_axis("hour").reset_index(name="cameras")
    data["window"] = np.select([data.hour.between(7, 9), data.hour.between(16, 18)], ["Morning", "Evening"], default="Other")
    bars = alt.Chart(data).mark_bar().encode(
        x=alt.X("hour:O", title="Busiest hour in Bangkok", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("cameras:Q", title="Number of cameras", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("window:N", title=None, scale=alt.Scale(domain=["Morning", "Evening", "Other"], range=[BLUE, ORANGE, GREY])),
        tooltip=[alt.Tooltip("hour:O", title="Hour"), alt.Tooltip("cameras:Q", title="Cameras")])
    st.altair_chart(bars.properties(height=300), width="stretch")
    st.caption("Each eligible camera contributes once, at the hour with its highest mean traffic index.")


def rain_and_traffic():
    keys = ["camera_id", "hour", "is_weekend"]
    hours = pd.read_csv(FEATURES / "hourly_features.csv", usecols=keys + [
        "precip_mm", "is_raining", "traffic_index", "two_wheeler_share"])
    daylight = hours.loc[hours.hour.between(6, 18) & hours.precip_mm.notna()]
    dry = daylight.loc[daylight.is_raining.eq(False)].groupby(keys)[["traffic_index", "two_wheeler_share"]].mean()
    rain = daylight.loc[daylight.is_raining.eq(True)].join(dry.add_prefix("dry_"), on=keys).dropna(subset=["dry_traffic_index"])
    metric = st.radio("Measure", ["Traffic index", "Two-wheeler/person share"], horizontal=True)
    field, fmt = ("traffic_index", ".3f") if metric == "Traffic index" else ("two_wheeler_share", ".1%")
    pairs = rain[["dry_" + field, field]].dropna()
    if pairs.empty:
        st.info("No matched daylight observations for this measure.")
        return
    data = pd.DataFrame({"weather": ["Matched dry", "Rain"], "mean": pairs.mean().to_numpy()})
    bars = alt.Chart(data).mark_bar(size=68).encode(
        x=alt.X("weather:N", title=None, sort=["Matched dry", "Rain"], axis=alt.Axis(labelAngle=0)),
        y=alt.Y("mean:Q", title=metric, axis=alt.Axis(format=fmt)),
        color=alt.Color("weather:N", scale=alt.Scale(domain=["Matched dry", "Rain"], range=[GREY, BLUE]), legend=None),
        tooltip=[alt.Tooltip("weather:N", title="Condition"), alt.Tooltip("mean:Q", title=metric, format=fmt)])
    st.altair_chart(bars.properties(height=280), width="stretch")
    st.caption(f"{len(pairs):,} rainy camera-hours matched to dry averages at the same camera, hour and day type, between 06:00 and 18:59.")


def nearby_places():
    sites = eligible_sites()
    sites["shops_restaurants"] = sites.n_shop + sites.n_restaurant
    features = {"Shops + restaurants (500 m)": "shops_restaurants", "Malls (500 m)": "n_mall",
                "Offices (500 m)": "n_office", "Hotels (500 m)": "n_hotel",
                "Stations within 1 km": "n_stations_1km", "Distance to station (m)": "dist_station_m"}
    label = st.selectbox("Nearby feature", list(features))
    field = features[label]
    dots = alt.Chart(sites).mark_circle(color=BLUE, size=74, opacity=.75).encode(
        x=alt.X(field + ":Q", title=label), y=alt.Y("traffic_level:Q", title="Mean vehicles in view"),
        tooltip=[alt.Tooltip("site_name:N", title="Site"), alt.Tooltip(field + ":Q", title=label),
                 alt.Tooltip("traffic_level:Q", title="Vehicles in view", format=".2f")])
    st.altair_chart(dots.interactive().properties(height=310), width="stretch")
    ranks = []
    for name, col in features.items():
        pair = sites[[col, "traffic_level"]].dropna().rank()
        ranks.append({"feature": name, "rho": pair[col].corr(pair.traffic_level)})
    bars = alt.Chart(pd.DataFrame(ranks)).mark_bar().encode(
        x=alt.X("rho:Q", title="Spearman rank correlation with traffic", scale=alt.Scale(domain=[-1, 1])),
        y=alt.Y("feature:N", sort="-x", title=None),
        color=alt.condition(alt.datum.rho < 0, alt.value(ORANGE), alt.value(BLUE)),
        tooltip=[alt.Tooltip("feature:N", title="Feature"), alt.Tooltip("rho:Q", title="Correlation", format=".3f")])
    st.altair_chart(bars.properties(height=180), width="stretch")


def weekend_activity():
    ordered = eligible_sites().dropna(subset=["weekend_ratio"]).sort_values("weekend_ratio")
    extremes = pd.concat([ordered.head(6), ordered.tail(6)]).drop_duplicates("site_id")
    bars = alt.Chart(extremes).mark_bar().encode(
        x=alt.X("weekend_ratio:Q", title="Weekend traffic as a share of weekday traffic", axis=alt.Axis(format="%")),
        y=alt.Y("site_name:N", title=None, sort=extremes.site_name.tolist(), axis=alt.Axis(labelLimit=220)),
        color=alt.condition(alt.datum.weekend_ratio < 1, alt.value(BLUE), alt.value(ORANGE)),
        tooltip=[alt.Tooltip("site_name:N", title="Site"), alt.Tooltip("weekend_ratio:Q", title="Weekend / weekday", format=".1%")])
    reference = alt.Chart(pd.DataFrame({"equal": [1]})).mark_rule(color=GREY, strokeDash=[4, 4]).encode(x="equal:Q")
    st.altair_chart((bars + reference).properties(height=340), width="stretch")
    st.caption("The six lowest and six highest site ratios. At 100%, weekday and weekend traffic levels are equal.")


def site_traffic_map():
    dots = alt.Chart(eligible_sites()).mark_circle(size=95, stroke="white", strokeWidth=.7).encode(
        longitude="longitude:Q", latitude="latitude:Q",
        color=alt.Color("traffic_level:Q", title="Vehicles in view", scale=alt.Scale(scheme="tealblues")),
        tooltip=[alt.Tooltip("site_name:N", title="Site"), alt.Tooltip("traffic_level:Q", title="Mean vehicles in view", format=".2f"),
                 alt.Tooltip("location_camera_id:N", title="Location camera")]).project(type="mercator")
    st.altair_chart(dots.properties(height=380), width="stretch")
    st.caption("Each point marks the recorded camera location used for that site. Darker points indicate more vehicles in view.")


def vehicle_mix():
    sites = eligible_sites().sort_values(["car_share", "site_id"])
    groups = {"car_share": "Cars", "two_wheeler_share": "Two-wheelers / people", "heavy_share": "Buses / trucks"}
    data = sites.melt(id_vars=["site_id", "site_name"], value_vars=list(groups), var_name="group", value_name="share")
    data["group"] = data.group.map(groups)
    data["stack_order"] = data.group.map({name: i for i, name in enumerate(groups.values())})
    bars = alt.Chart(data).mark_bar().encode(
        x=alt.X("site_id:O", title="Sites ordered by car share", sort=sites.site_id.tolist(),
                axis=alt.Axis(values=sites.site_id.iloc[::4].tolist(), labelAngle=0)),
        y=alt.Y("share:Q", stack="zero", title="Share of counted objects", axis=alt.Axis(format="%")),
        color=alt.Color("group:N", title=None, scale=alt.Scale(domain=list(groups.values()), range=[BLUE, ORANGE, GREY]),
                        legend=alt.Legend(orient="top")), order="stack_order:Q",
        tooltip=[alt.Tooltip("site_name:N", title="Site"), alt.Tooltip("group:N", title="Group"),
                 alt.Tooltip("share:Q", title="Share", format=".1%")])
    st.altair_chart(bars.properties(height=320), width="stretch")
    st.caption("Each column is one site. The detector groups two-wheelers and people together.")


def site_clusters():
    clusters = pd.read_csv(OUTPUT / "05_model/clusters.csv")
    sites = clusters.merge(eligible_sites()[["site_id", "latitude", "longitude", "traffic_level"]],
                           on="site_id", validate="one_to_one")
    view = st.radio("Cluster view", ["Map", "Traffic and location profiles"], horizontal=True)
    color = alt.Color("site_type:N", title="Site type", scale=alt.Scale(scheme="tableau10"),
                      legend=alt.Legend(orient="bottom", labelLimit=500, columns=1))
    tips = [alt.Tooltip("site_name:N", title="Site"), alt.Tooltip("site_type:N", title="Site type"),
            alt.Tooltip("traffic_level:Q", title="Vehicles in view", format=".2f")]
    if view == "Map":
        dots = alt.Chart(sites).mark_circle(opacity=.85, stroke="white", strokeWidth=.7).encode(
            longitude="longitude:Q", latitude="latitude:Q", color=color, tooltip=tips,
            size=alt.Size("traffic_level:Q", title="Vehicles in view", scale=alt.Scale(range=[35, 320]))).project(type="mercator")
    else:
        # The notebook projects the nine standardised features onto two principal components.
        features = ["am_peak", "midday", "pm_peak", "weekend_ratio", "car_share", "two_wheeler_share",
                    "commercial", "offices", "station_closeness"]
        raw = sites[features]
        z = (raw - raw.mean()) / raw.std(ddof=0).replace(0, 1)
        _, _, axes = np.linalg.svd(z - z.mean(), full_matrices=False)
        for axis in axes[:2]:
            axis *= np.sign(axis[np.abs(axis).argmax()])
        sites[["pc1", "pc2"]] = (z - z.mean()).to_numpy() @ axes[:2].T
        dots = alt.Chart(sites).mark_circle(size=80, opacity=.8).encode(
            x=alt.X("pc1:Q", title="First principal component"), y=alt.Y("pc2:Q", title="Second principal component"),
            color=color, tooltip=tips).interactive()
        st.caption("Sites close together have similar traffic and location profiles along these two components.")
    st.altair_chart(dots.properties(height=350), width="stretch")


INSIGHT_CHARTS = {
    "Hourly traffic": hourly_traffic_chart,
    "Day of the week": day_of_week,
    "Peak hours": peak_hours,
    "Rain and traffic": rain_and_traffic,
    "Nearby places and traffic": nearby_places,
    "Weekend activity": weekend_activity,
    "Site traffic map": site_traffic_map,
    "Vehicle mix by site": vehicle_mix,
    "Site clusters": site_clusters,
}
