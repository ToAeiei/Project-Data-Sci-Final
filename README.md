# Bangkok Smart Billboard Intelligence

**2190513 Data Science (ICE), 2026/1 · Bangkok CCTV Image Analysis project**

Some Bangkok intersections are busy in the morning. Others see more traffic at lunch or in the evening. This project uses a week of CCTV observations to shortlist locations and time slots for a digital billboard campaign.

The analysis starts with about 61,000 images from 100 Bangkok traffic cameras. YOLO counts the vehicles in view. Nearby shops, offices and rail stations help distinguish sites with similar traffic levels. The score estimates potential exposure. The dataset does not tell us whether a billboard exists at a site, how many people would see it or what an ad would cost.

The [project guide](PROJECT_GUIDE.md) covers the data, notebooks and dashboard.

## Pipeline

| Step | Entry point | What it does | Main output |
|---|---|---|---|
| 1 | `01_yolo_vehicle_counting.ipynb` | YOLO11l counts cars, buses, trucks and two-wheelers in every image; cleaning (duplicates, frozen/blank/dark frames, camera names) | `output/01_counts/counts_clean.csv` |
| 2 | `02_external_data.ipynb` | Collects 3 external sources (see below) | `output/02_external/` |
| 3 | `03_integration_features.ipynb` | Joins everything; camera × hour table, traffic index, camera and site features | `output/03_features/` |
| 4 | `04_eda_insights.ipynb` | 8 charts, including site traffic and vehicle mix, with computed findings | `output/04_eda/findings.md` |
| 5 | `05_modeling.ipynb` | Potential Score + sensitivity analysis, campaign presets, K-Means site types, Random Forest, best hours | `output/05_model/recommendations.csv` |
| 6 | `06_recommendations.py` | Combines the top five sites per campaign with weekday and weekend hours | [Campaign shortlist](app/data/campaign_shortlist.csv) |
| 7 | [Streamlit dashboard](app/app.py) | Conclusions with supporting charts, campaign planner, site explorer, all charts | Interactive app |

```
CCTV images ─► [1] YOLO + cleaning ─┐
OpenStreetMap ─┐                     ├─► [3] integration ─► [4] EDA ─► [5] models ─► [6] recommendations ─► [7] dashboard
Open-Meteo ────┼─► [2] external data ┘
Wikipedia ─────┘
```

## Data

* **CCTV images** (course dataset): 100 cameras, 25–31 Aug 2026, 06:00–21:00, ~10-minute interval, 352×288 px. Not in this repo (2 GB); download from the course Google Drive and place in `cctv_images/<camera_id>/`.
* **`cctv_info.csv`**: camera id, names (Thai/English) and coordinates.

### External sources (required web-scraping task)

| Source | Method | Used for |
|---|---|---|
| **OpenStreetMap** (Overpass API) | API | shops, restaurants, malls, offices, schools, hospitals, hotels within 500 m of each camera |
| **Open-Meteo** (Historical Weather API) | API | hourly rain, temperature and cloud cover per camera area |
| **Wikipedia**: List of rapid transit stations in Bangkok | HTML scraping (BeautifulSoup) + Wikipedia API for coordinates; OpenStreetMap fallback for 28 stations without coordinates | distance to the nearest BTS/MRT/ARL/SRT station |

Raw API/HTML responses are cached in `output/02_external/raw/`, so the exact results can be reproduced offline.

## Key ideas

* **Level vs shape.** Each camera sees the road from a different angle, so raw counts are not comparable between cameras. Time patterns use the **traffic index** (count ÷ the camera's own median); location comparisons use the traffic level only for cameras with a usable view.
* **Camera review.** All 100 views were checked visually (`output/01_counts/review/`); 5 cameras whose view is too far or hazy for YOLO are excluded from traffic profiles, models and rankings.
* **Robust ranking.** The default weights (traffic 40 / commercial 30 / people 20 / transit 10) are tested against 1,000 random weight sets.

## How to run

```bash
pip install -r requirements.txt
```
Run the notebooks in order (1 → 5) from this folder in VS Code / Jupyter, or in Google Colab (paths are set in each notebook's first cells).
With the committed Step 1 and 2 datasets, run notebooks 03, 04 and 05 directly to rebuild the analysis offline. The Random Forest holds out entire sites in five folds.

Step 1 needs a GPU (Colab T4: ~1 hour for all images); steps 2–5 run on a laptop in minutes.
All random steps use `RANDOM_STATE = 42`, so results are reproducible.

## Run the campaign planner

From the repository root on Python 3.11 or newer:

```bash
python -m pip install -r app/requirements.txt
python 06_recommendations.py
python -m streamlit run app/app.py
```

The shortlist is already committed, so the dashboard can also start directly. It has three pages:

* **Conclusions** (opening page): our six conclusions (where, when, per-site hours, which campaign fits which place, rain, why cameras are needed), each backed by its chart, then the top five sites with hours to book.
* **Campaign planner**: a preset campaign or custom weights → five sites with their best hours on a street map, downloadable as CSV.
* **Explore a site**: score, robustness, best hours, hourly rhythm, vehicle mix, places within 500 m and a location map for any ranked site (`?site=<id>` links straight to a site).
* **All charts**: the nine analysis charts and the written findings.

The street basemap (CARTO, no key) needs an internet connection; everything else runs offline. The theme is in `.streamlit/config.toml`.

## Limitations

* One week of data; images only 06:00–21:00.
* Counts are *vehicles in view* (depends on camera angle), not true traffic flow.
* Pretrained YOLO misses many small/rear-facing motorbikes in 352×288 frames and sees less after dark; tiled inference was tested and helps on clear views but not on the hardest cameras.

## Use of generative AI

Claude (Anthropic) was used to help write and debug the notebooks, review the camera views and draft documentation. OpenAI Codex revised and reran Steps 3–5 using the saved inputs, then checked the generated tables, metrics and figures. Codex also built and tested the campaign shortlist and dashboard. Claude reviewed the dashboard, fixed the hourly chart axis and redesigned the dashboard around the conclusions (Conclusions, Campaign planner, Explore a site, All charts).
