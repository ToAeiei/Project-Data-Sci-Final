"""Shared data, colours and small UI helpers for the Bangkok billboard dashboard."""
from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st

APP = Path(__file__).resolve().parent
OUTPUT = APP.parent / "output"

# one colour per site type, used everywhere (map, cards, charts)
TYPE_COLORS = {
    "Commercial & motorbike street": "#E07A2F",
    "Car commuter road": "#2F6FB0",
    "Weekday office corridor": "#7B4FB8",
}
WEEKDAY, WEEKEND, GREY, INK, ACCENT = "#22698A", "#C2552B", "#8A94A6", "#1B2430", "#E4572E"
FACTORS = {"traffic": "Traffic", "commercial": "Shops & food", "people": "Offices & schools",
           "transit": "Rail access", "car": "Car share"}
DEFAULT_WEIGHTS = {"traffic": 40, "commercial": 30, "people": 20, "transit": 10, "car": 0}


def type_color(site_type: str) -> str:
    return TYPE_COLORS.get(site_type, GREY)


def hex_to_rgb(h: str, alpha: int = 210) -> list[int]:
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [alpha]


@st.cache_data
def load():
    """All tables the dashboard needs, read once."""
    sites = pd.read_csv(OUTPUT / "05_model/recommendations.csv")
    feats = pd.read_csv(OUTPUT / "03_features/site_features.csv")
    extra = ["heavy_share", "two_wheeler_share", "n_education", "n_hospital", "n_hotel",
             "n_stations_1km", "peak_hour", "location_camera_id"]
    sites = sites.merge(feats[["site_id", *extra]], on="site_id", validate="one_to_one")
    sites["short"] = sites.site_name.str.replace(
        r"^(Footbridge Near|Footbridge|Traffic Lights Near|In Front Of|Near The|Near|Central Barrier)\s+",
        "", regex=True).str.replace(r"\s+(Intersection)$", "", regex=True)
    return {
        "sites": sites.sort_values("rank").reset_index(drop=True),
        "hourly": pd.read_csv(OUTPUT / "03_features/hourly_features.csv"),
        "profile": pd.read_csv(OUTPUT / "03_features/site_hourly_profile.csv"),
        "cameras": pd.read_csv(OUTPUT / "03_features/camera_features.csv"),
        "clusters": pd.read_csv(OUTPUT / "05_model/cluster_profiles.csv"),
        "shortlist": pd.read_csv(APP / "data/campaign_shortlist.csv"),   # built and checked by 06_recommendations.py
        "stations": pd.read_csv(OUTPUT / "02_external/stations.csv"),
        "n_images": len(pd.read_csv(OUTPUT / "01_counts/counts_clean.csv", usecols=["camera_id"])),
        "rf": pd.read_json(OUTPUT / "05_model/rf_results.json", typ="series"),
    }


def style():
    """Global look: hide Streamlit chrome, cards, chapter headers."""
    st.markdown(f"""
    <style>
      #MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"], .stAppDeployButton {{display: none !important;}}
      .block-container {{padding-top: 2rem; max-width: 1180px;}}
      h1, h2, h3 {{letter-spacing: -0.01em; color: {INK};}}
      .hero {{padding: 2.2rem 2.4rem; border-radius: 18px; color: white;
              background: linear-gradient(120deg, #13263A 0%, #1E4E6B 60%, #2B7A8C 100%);}}
      .hero h1 {{color: white; font-size: 2.5rem; margin: 0 0 .4rem 0; line-height: 1.15;}}
      .hero p {{font-size: 1.1rem; opacity: .9; margin: 0; max-width: 46rem;}}
      .kpis {{display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 1.2rem 0 .4rem 0;}}
      .kpi {{background: #F4F6F9; border-radius: 14px; padding: 1rem 1.1rem;}}
      .kpi b {{display: block; font-size: 1.9rem; color: {INK}; line-height: 1.1;}}
      .kpi span {{color: #5B6676; font-size: .9rem;}}
      .chapter {{margin-top: 3.2rem; padding-top: .6rem; border-top: 1px solid #E3E7EE;}}
      .chapter .num {{color: {ACCENT}; font-weight: 700; font-size: .85rem; letter-spacing: .08em;}}
      .chapter h2 {{margin: .2rem 0 .3rem 0; font-size: 1.75rem;}}
      .chapter p.lead {{color: #4A5463; font-size: 1.05rem; margin: 0 0 .6rem 0; max-width: 52rem;}}
      .sowhat {{background: #FFF4EE; border-left: 4px solid {ACCENT}; padding: .8rem 1rem;
                border-radius: 8px; margin: .6rem 0 0 0; color: {INK};}}
      .card {{border: 1px solid #E3E7EE; border-radius: 14px; padding: 1rem 1.1rem; height: 100%;
              background: white;}}
      .card .rank {{font-size: .8rem; color: #5B6676; font-weight: 600;}}
      .card h4 {{margin: .2rem 0 .5rem 0; font-size: 1.05rem; line-height: 1.25; color: {INK};}}
      .card .score {{font-size: 1.8rem; font-weight: 700; color: {INK};}}
      .card .meta {{color: #5B6676; font-size: .85rem; line-height: 1.5;}}
      .chip {{display: inline-block; padding: .12rem .55rem; border-radius: 999px; font-size: .75rem;
              font-weight: 600; color: white;}}
      .flow {{display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: .6rem 0;}}
      .flow div {{background: #F4F6F9; border-radius: 12px; padding: .8rem; font-size: .88rem; color: {INK};}}
      .flow b {{display: block; color: {ACCENT}; font-size: .8rem; margin-bottom: .2rem;}}
      .concl-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:.4rem 0 1.4rem}}
.concl{{background:#F4F6F9;border-radius:12px;padding:.9rem 1.05rem;border-top:4px solid #E4572E}}
.concl .tag{{font-size:.75rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#E4572E}}
.concl h4{{margin:.25rem 0 .35rem;font-size:1.08rem;line-height:1.3}}
.concl p{{margin:0;font-size:.88rem;color:#3C4757;line-height:1.45}}
.ptitle{{font-weight:700;font-size:1.02rem;margin:.6rem 0 .2rem}}
.ptitle span{{display:inline-block;background:#E4572E;color:#fff;border-radius:50%;width:1.45rem;height:1.45rem;
 text-align:center;line-height:1.45rem;font-size:.8rem;margin-right:.45rem}}
@media (max-width:800px){{.concl-grid{{grid-template-columns:1fr}}}}
@media (max-width: 800px) {{ .kpis, .flow {{grid-template-columns: repeat(2, 1fr);}} }}
    </style>""", unsafe_allow_html=True)
    st.markdown("""<style>
      /* app header: full-width navy title bar + tab row (built in app.py) */
      header[data-testid="stHeader"] {display: none !important;}
      .block-container {padding-top: 0 !important;}
      div[data-testid="stElementContainer"]:has(> div > div > style:only-child),
      div[data-testid="stElementContainer"]:has(style):not(:has(div.appbar, div.pagehead, h1, h2, h3, p, span, img)) {display: none !important;}
      .appbar {margin: 0 calc(50% - 50vw); padding: .85rem calc(50vw - 50% + .2rem);
        background: #2C4A6E; color: #fff; display: flex; justify-content: space-between; align-items: center;
        border-bottom: 3px solid #E4572E;}
      .appbar .brand {display: flex; align-items: center; gap: .75rem; font-weight: 800; font-size: 1.35rem;
        letter-spacing: .02em;}
      .appbar .logo {width: 30px; height: 30px; background: #fff; border-radius: 4px; display: inline-flex;
        flex-direction: column; justify-content: center; align-items: center; gap: 3px;
        box-shadow: 2px 2px 0 rgba(0,0,0,.35);}
      .appbar .logo i {display: block; width: 14px; height: 2px; background: #2C4A6E;}
      .appbar .meta {font-size: .95rem; opacity: .9;}
      .st-key-tabs {width: 100vw !important; max-width: 100vw !important; margin: 0 calc(50% - 50vw) .4rem;
        padding: .55rem calc(50vw - 50%) .55rem;
        background: #E9EDF2; border-bottom: 1px solid #D5DCE5;}
      .st-key-tabs a[data-testid="stPageLink-NavLink"] {background: #fff; border: 1px solid #C9D2DE;
        border-radius: 6px; padding: .3rem 1rem; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,.06);
        transition: background .15s, border-color .15s, transform .15s;}
      .st-key-tabs a[data-testid="stPageLink-NavLink"] p {color: #2C4A6E; font-weight: 700; font-size: .92rem;}
      .st-key-tabs a[data-testid="stPageLink-NavLink"]:hover {background: #F3F6FA; border-color: #2C4A6E;
        transform: translateY(-1px);}
    </style>""", unsafe_allow_html=True)


def chapter(num: int, title: str, lead: str):
    st.markdown(f'<div class="chapter"><div class="num">CHAPTER {num}</div><h2>{title}</h2>'
                f'<p class="lead">{lead}</p></div>', unsafe_allow_html=True)


def so_what(text: str):
    st.markdown(f'<div class="sowhat"><b>So what?</b> {text}</div>', unsafe_allow_html=True)


def chip(site_type: str) -> str:
    return f'<span class="chip" style="background:{type_color(site_type)}">{site_type}</span>'


def pct(x: float) -> str:
    """Share as %, keeping one decimal near 100% so 99.5% isn't shown as 100%."""
    return f"{x:.1%}" if 0.99 <= x < 1 else f"{x:.0%}"


def hours_text(s: str) -> str:
    """'12:00, 17:00, 18:00' -> '12:00 · 17:00 · 18:00' in time order."""
    return " · ".join(sorted(str(s).split(", ")))


def footer():
    st.divider()
    st.caption("Potential exposure from one week of CCTV (25–31 Aug 2026, 06:00–21:00). Counts are vehicles in "
               "view and depend on each camera's angle; YOLO misses some small motorbikes and sees less after dark. "
               "Billboard availability, real impressions, prices and returns need separate evidence.")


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
