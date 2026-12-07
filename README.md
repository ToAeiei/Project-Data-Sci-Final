# Bangkok Smart Billboard Intelligence

**2190513 Data Science (ICE), 2026/1 · Bangkok CCTV Image Analysis project**

Where should an advertiser put a billboard in Bangkok, when should a digital billboard show the ad, and which kind of campaign fits each place?
We turn ~61,000 raw CCTV images from 100 BMA traffic cameras into vehicle counts with YOLO, combine them with three external data sources, and produce a **Billboard Potential Score**, site types and best time slots, presented in a dashboard.

> 📘 **Teammates: start with [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md).** It covers the full context, every decision and why, a data dictionary, results, limitations and the to-do checklist.

> The score measures **potential exposure** (vehicles in view + what is around the site), not real impressions or ROI: we have no billboard positions, prices or passenger counts.

## Pipeline

| Step | Notebook | What it does | Main output |
|---|---|---|---|
| 1 | `01_yolo_vehicle_counting.ipynb` | YOLO11l counts cars, buses, trucks and two-wheelers in every image; cleaning (duplicates, frozen/blank/dark frames, camera names) | `output/01_counts/counts_clean.csv` |
| 2 | `02_external_data.ipynb` | Collects 3 external sources (see below) | `output/02_external/` |
| 3 | `03_integration_features.ipynb` | Joins everything; camera × hour table, traffic index, camera and site features | `output/03_features/` |
| 4 | `04_eda_insights.ipynb` | 8 charts, including site traffic and vehicle mix, with computed findings | `output/04_eda/findings.md` |
| 5 | `05_modeling.ipynb` | Potential Score + sensitivity analysis, campaign presets, K-Means site types, Random Forest, best hours | `output/05_model/recommendations.csv` |

```
CCTV images ─► [1] YOLO + cleaning ─┐
OpenStreetMap ─┐                     ├─► [3] integration ─► [4] EDA ─► [5] models ─► dashboard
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

## Limitations

* One week of data; images only 06:00–21:00.
* Counts are *vehicles in view* (depends on camera angle), not true traffic flow.
* Pretrained YOLO misses many small/rear-facing motorbikes in 352×288 frames and sees less after dark; tiled inference was tested and helps on clear views but not on the hardest cameras.

## Use of generative AI

Claude (Anthropic) was used to help write and debug the notebooks, review the camera views and draft documentation. OpenAI Codex revised and reran Steps 3–5 using the saved inputs, then checked the generated tables, metrics and figures.
