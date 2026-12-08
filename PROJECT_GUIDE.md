# Bangkok Smart Billboard Intelligence | Project guide

> Last updated: **Tue 8 Dec 2026, 22:10** · Deadline: **Thu 10 Dec 2026** (MyCourseVille)

---

## 0. Read this first (status on Tue 8 Dec, night)

**Where we are:** Steps 1–6 are done and verified. The dashboard (Step 7) was redesigned and checked on Tue 8 Dec. What's left is the **slides, the video and the submission** (§12).

### ⚠️ Flags: things you must know

| # | Flag | What to do |
|---|---|---|
| 1 | 🔴 **The new dashboard is on `main`** (merged as PR #4 on 8 Dec). | **Teammates: `git pull` on `main`, restart Streamlit, click through every page** and tell the team if anything looks wrong. |
| 2 | 🔴 **Use the numbers in §0 "Official numbers" in the slides and the video.** | They are what the notebooks and the dashboard show. Don't copy numbers from older chats or drafts. |
| 3 | 🟠 **Morning/evening peak count = 35 and 35 cameras** (of 95), using **07–09** and **16–18**. | An earlier dashboard version said 39 and 36 (it used 06–10 and 15–19). Fixed on 8 Dec so the dashboard matches `findings.md`. Don't use 39/36. |
| 4 | 🟠 **Rain does not change traffic.** Use the *matched* comparison: 1.080× (rain) vs 1.098× (dry) usual, two-wheeler share 26% vs 26%. | An early draft claimed "motorbike share drops in rain". That was **wrong** (rainy hours happened at different times/cameras: confounding). Never use that claim. |
| 5 | 🟠 **Random Forest: R² 0.36 vs baseline 0.34.** | It is *not* a good predictor and we don't say it is. The point: map + weather data can't replace cameras, so measuring traffic with CCTV is necessary. Removed from the main dashboard page (hard to read); explain it in the slides instead. |
| 6 | 🟠 **Camera review was AI-assisted.** | Still open: **everyone flips through `output/01_counts/review/review_sheet_1..4.jpg`** and agrees with the 5 `poor` cameras (§6, Step 1). |
| 7 | 🟡 **Say "potential exposure", never "impressions" or "ROI".** | We have no billboard locations, prices or passenger counts. |
| 8 | 🟡 **After pulling dashboard changes, restart Streamlit** (Ctrl + C, then run again). | Streamlit keeps the old `app/common.py` in memory; a browser refresh is not enough. Symptom: `ImportError: cannot import name ...` or missing styling. |
| 9 | 🟡 **The street map needs internet** (CARTO tiles). | Record the demo online, or the map shows dots without streets. Everything else runs offline. |
| 10 | 🟡 **`scikit-learn` is pinned to 1.8.0.** | Other versions split the GroupKFold folds differently and give a slightly different R². |

### Official numbers (all computed from `output/`, checked 8 Dec)

| What | Number | Source file |
|---|---|---|
| Images / usable frames | 61,319 images, 99.2% usable | `01_counts/counts_clean.csv` |
| Cameras → sites | 100 cameras → 85 sites; **81 ranked** (poor-only sites excluded) | `03_features/site_features.csv`, `05_model/recommendations.csv` |
| External data | 18,688 POIs (OSM), hourly weather (Open-Meteo), 190 rail stations (Wikipedia) | `02_external/` |
| **#1 site** | **Surasak, 89.4/100**, top 10 in **99.5%** of 1,000 random weightings | `05_model/recommendations.csv`, `model_summary.md` |
| Robust sites | **8 sites** stay top 10 in ≥ 70% of weightings | `recommendations.csv` (`top10_share`) |
| Weekday rush hours | **07:00 (1.33× usual)** and **17:00 (1.37×)** | `03_features/hourly_features.csv`, `findings.md` |
| Weekend | **24% quieter** (76% of weekday), one peak at **12:00 (1.11×)** | same |
| Peak hour per camera | **35** peak at 07–09, **35** at 16–18 (of 95 eligible cameras) | `03_features/camera_features.csv`, `findings.md` |
| Traffic vs shops | barely related, Spearman **ρ = 0.15** | `recommendations.csv` |
| Site types (K-Means, k = 3) | **46** Car commuter roads, **30** Commercial & motorbike streets, **5** Weekday office corridors | `05_model/cluster_profiles.csv` |
| Rain (matched) | 1,380 rainy camera-hours: **1.080×** vs **1.098×** dry (−1.6%); two-wheeler share 26% vs 26% | `findings.md` |
| Random Forest (held-out sites) | R² **0.36** vs daily-rhythm baseline **0.34** | `05_model/rf_results.json` |
| Score weights | traffic 40%, shops & food 30%, offices & schools 20%, rail 10% (reproduce every score exactly) | `05_model/model_summary.md` |

---

## 1. Assignment

**Course:** 2190513 Data Science (ICE), 2026/1, *Bangkok CCTV Image Analysis* (20% of the grade).

We were given ~61,000 raw images from **100 BMA traffic cameras** (one week, 25–31 Aug 2026). We must turn them into structured data, analyse spatial/temporal patterns, and present insights in a dashboard.

**Required components** (all must exist):

| Component | Requirement | Where we cover it |
|---|---|---|
| 1. Data Engineering | cleaning + preparation (scraping does **not** count here) | Steps 1 and 3 |
| 2. Data Science | analytical methods for patterns / insights | Steps 4 and 5 |
| 3. Visualization | Streamlit or a BI dashboard | Step 7, [Streamlit dashboard](app/app.py) |
| 4. Insights | the outcome of the analysis | `findings.md`, `model_summary.md`, recommendations |
| **Required extra task** | data from **≥3 additional sources** via scraping/APIs | Step 2: OpenStreetMap, Open-Meteo, Wikipedia |

**Grading:** Implementation 15% (completeness, effort, execution, technical quality, extra data) + Submission package 5% (video quality).

**Submission package:**
* 15-minute video on YouTube (unlisted or public), shared in Discord **#project-showroom** with a short description. Must contain: (1) the data used incl. extra sources, (2) each component with a **diagram of how they connect** + results, (3) a **demo** of interesting results.
* Source code + slides (PDF).
* A Google Drive folder link on MyCourseVille with **viewer access for anyone**. ⚠️ *If the YouTube or Drive link can't be opened, the score is 0.* Test both in an incognito window.
* Gen AI is allowed, but we must **say where and why** we used it (see §11).

---

## 2. Our project idea

### Bangkok Smart Billboard Intelligence
**Business question:** an advertiser has budget for a few billboards in Bangkok.
1. **Where** should they go?
2. **When** should a *digital* billboard show the ad?
3. **Which kind of campaign** fits each place?

**Our answer:** a **Billboard Potential Score** per site, **site types** (K-Means), **best hours** per site, and **campaign presets**, all shown in a Streamlit dashboard.

> ⚠️ Always call it **potential** exposure. We don't have billboard locations, viewing angles, prices or passenger counts, so we can't claim real impressions or ROI.

---

## 3. Status

| Step | Notebook | Status | Who runs it |
|---|---|---|---|
| 1. YOLO counting + cleaning | `01_yolo_vehicle_counting.ipynb` | ✅ done (ran on Colab T4, outputs saved in the notebook) | done |
| 2. External data (3 sources) | `02_external_data.ipynb` | ✅ done | done |
| 3. Integration + features | `03_integration_features.ipynb` | ✅ done | done |
| 4. EDA + findings | `04_eda_insights.ipynb` | ✅ rerun from saved inputs | outputs verified |
| 5. Modeling + recommendations | `05_modeling.ipynb` | ✅ rerun from saved inputs | outputs verified |
| 6. Campaign recommendations | `06_recommendations.py` | ✅ done: five ranked sites per campaign, with hours ([CSV](app/data/campaign_shortlist.csv)) | done |
| 7. Streamlit dashboard | `app/app.py` | ✅ redesigned + checked 8 Dec, merged into `main` (PR #4) (§6, Step 7) | [Run locally](README.md#run-the-campaign-planner) |
| 8. Slides (PDF) | | ⏳ to do (Tue–Wed) | |
| 8. 15-min video + YouTube | | ⏳ to do (Wed 9 Dec) | |
| 8. Drive folder + MCV + Discord | | ⏳ to do (Thu 10 Dec) | |

---

## 4. Pipeline: how the pieces connect

```
                 ┌─────────────────────────┐
 61k CCTV images │ 1. YOLO11l + cleaning   │──► counts_clean.csv (1 row / image)
 cctv_info.csv ─►│    camera review        │──► cameras.csv, review/camera_review.csv
                 └─────────────────────────┘
 OpenStreetMap ─┐
 Open-Meteo ────┼─► 2. External data ──► pois.csv, weather_hourly.csv, camera_stations.csv
 Wikipedia ─────┘
                 ┌─────────────────────────┐
 (all of above) ►│ 3. Integration          │──► hourly_features.csv (camera × hour)
                 │    traffic index, sites │──► camera_features.csv, site_features.csv,
                 └─────────────────────────┘    site_hourly_profile.csv
                          │
             ┌────────────┴────────────┐
             ▼                         ▼
   4. EDA (8 charts,          5. Score + sensitivity, presets,
      findings.md)               K-Means, Random Forest, best hours
             └────────────┬────────────┘
                          ▼
                 6. Campaign shortlist  ──►  7. Streamlit dashboard
```

Each step only reads the **output files** of the previous steps, so you can re-run any later step without re-running YOLO.

---

## 5. Folder structure (what every file is)

```
Data Sci project/
├── README.md                      short public summary
├── PROJECT_GUIDE.md               ← this file
├── requirements.txt               Python packages
├── .gitignore                     keeps images / model / cache out of git
├── cctv_info.csv                  course file: camera id, names (TH/EN), lat/lon
├── cctv_images/                   ⛔ NOT in git (2 GB). Download from the course Drive
├── yolo11l.pt                     ⛔ NOT in git (51 MB). Auto-downloaded by ultralytics
├── 01_yolo_vehicle_counting.ipynb
├── 02_external_data.ipynb
├── 03_integration_features.ipynb
├── 04_eda_insights.ipynb
├── 05_modeling.ipynb
├── 06_recommendations.py          builds app/data/campaign_shortlist.csv (top 5 per campaign + hours)
├── .streamlit/config.toml         dashboard theme (colours, font)
├── app/                           Streamlit dashboard (Step 7)
│   ├── app.py                     entry point: title, page menu
│   ├── conclusions.py             Conclusions page (opens first)
│   ├── planner.py                 Campaign planner page
│   ├── explore.py                 Explore a site page
│   ├── all_charts.py              All charts page (uses insights_charts.py)
│   ├── insights_charts.py         the nine analysis charts
│   ├── common.py                  data loading, colours, map, chart style
│   ├── requirements.txt           dashboard packages (streamlit, plotly, pydeck, scipy…)
│   └── data/campaign_shortlist.csv
└── output/
    ├── 01_counts/
    │   ├── counts_clean.csv           1 row per image, vehicle counts + quality flags (main step-1 output)
    │   ├── cameras.csv                1 row per camera, cleaned names + site grouping
    │   ├── detections_raw.parquet     every YOLO box (conf ≥ 0.08): lets us re-tune thresholds WITHOUT re-running YOLO
    │   ├── qa_samples.png             12 random annotated frames (quality check)
    │   ├── parts/                     ⛔ not in git: per-camera intermediate files (used to resume Colab)
    │   └── review/
    │       ├── review_sheet_1..4.jpg  1 rush-hour frame per camera with YOLO boxes (all 100 cameras)
    │       ├── camera_review.csv      13 flagged cameras (poor / partial / pedestrian_heavy) + reason
    │       ├── review_boxes.csv       data behind the sheets
    │       └── make_review_sheets.py  script that draws the sheets
    ├── 02_external/
    │   ├── pois.csv                   POI counts within 500 m of each camera
    │   ├── pois_raw.csv               every POI (18,688) with category + coordinates
    │   ├── weather_hourly.csv         camera × hour weather
    │   ├── stations.csv               190 rail stations (scraped) with coordinates + source
    │   ├── camera_stations.csv        nearest station + distance per camera
    │   ├── external_overview.png      map of cameras/shops/stations + rain heatmap
    │   └── raw/                       cached raw API/HTML responses → exact results reproducible offline
    ├── 03_features/
    │   ├── hourly_features.csv        camera × date × hour (9,699 eligible rows): main analysis table
    │   ├── camera_features.csv        1 row per camera (100)
    │   ├── site_features.csv          1 row per site (85)
    │   ├── site_hourly_profile.csv    site × weekday/weekend × hour
    │   └── overview.png
    ├── 04_eda/
    │   ├── findings.md                the written insights (auto-generated from data)
    │   └── figures/01..08_*.png       the 8 EDA charts (use in slides)
    └── 05_model/
        ├── scores.csv                 Potential Score + factor scores + robustness per site
        ├── preset_rankings.csv        top 10 sites for each campaign preset
        ├── clusters.csv               K-Means site type per site
        ├── best_hours.csv             top-3 hours per site, weekday & weekend
        ├── recommendations.csv        everything joined: the final answer table (dashboard reads this)
        ├── rf_results.json            Random Forest metrics + seeds + library versions
        ├── rf_importance.csv          feature importance
        ├── model_summary.md           written summary of model results
        └── figures/                   score/sensitivity, choose-k, site types, random forest charts
```

---

## 6. Step by step: what each notebook does and the decisions behind it

### Step 1: YOLO counting + cleaning (`01_yolo_vehicle_counting.ipynb`)
**In:** `cctv_images/<camera_id>/*.jpg`, `cctv_info.csv` · **Out:** `output/01_counts/`

1. Index all images; parse `camera_id` and `timestamp` from the file name (`176_<place>_<detail>_20260828_173620.jpg`).
2. Quality metrics per image: brightness, contrast, sharpness, MD5 hash.
3. YOLO11l detection; save **all** boxes with conf ≥ 0.08.
4. Clean: remove duplicate uploads, flag frozen/blank/dark frames, fix camera names, group cameras into sites.
5. Count vehicles per image.

**Decisions and why**

| Decision | Why |
|---|---|
| **YOLO11l, imgsz 640** | Images are only **352×288 px**. We tested n/s/m/l and 640/960/1280: `l` @ 640 found the most small vehicles; bigger image sizes were *worse*. |
| **Ran on Colab T4 GPU** | On the Mac GPU (MPS) YOLO took ~9 s/image and the NMS step timed out → **lost detections**. CPU was too slow. Colab T4: ~1 hour for everything. |
| **Saved raw boxes at conf ≥ 0.08** (+ max 100 boxes/image) | Lets us change counting thresholds later without re-running YOLO. 0.08 (not 0.05) + `max_det` keeps the NMS step fast and stable. |
| **Per-class thresholds**: car 0.25, bus/truck 0.30, motorcycle 0.10, person 0.15 | Pretrained YOLO gives low confidence to the tiny, rear-facing Bangkok motorbikes, so they need a lower threshold. |
| **`two_wheeler_or_person`** = overlapping motorcycle + person boxes merged into one | YOLO often detects the **rider as "person"** and misses the bike. Merging counts each motorbike once. Pedestrians on the footpath can also enter this count. |
| Duplicates removed by **MD5 + same camera + same time** | 16 images were uploaded twice (`... (a2fb6251).jpg`). A repeated MD5 at a *later* time means a frozen camera instead (none found). |
| Frame flags: `is_blank` (contrast < 8 or unreadable), `is_dark` (brightness < 50) | 0.8% of frames are invalid; result: 99.2% usable. |
| **Camera names fixed**: 4 cameras named "connect BMAcctv", 1 with a "17/5000" Google-Translate artifact | Dirty data in the course file. |
| **Sites**: cameras at the same place grouped (`site_id`) | e.g. 118/119/120 all watch Ratchada-Sutthisan. A billboard is placed at a *site*, so we must not double-count. |
| Tested **tiled inference** (cut image into tiles, enlarge, detect, merge) | +50–65% vehicles on busy clear views, but did **not** fix the hardest cameras, added false "persons", and was 4–9× slower. Not used for the full run; mention as "improvement tested" in slides. |

**Camera review** (`output/01_counts/review/`): all 100 views were checked visually (one weekday 17:30 frame each, AI-assisted, to be confirmed by the team).

| Flag | Cameras | Meaning | Effect |
|---|---|---|---|
| `poor` | 1815, 1188, 939, 572, 170 | view too far/small/hazy, YOLO misses most vehicles | **excluded** from all traffic estimates, EDA, ranking, clustering and time recommendations |
| `partial` | 206, 529, 915, 938, 1408 | far lanes undercounted | kept, noted |
| `pedestrian_heavy` | 603, 1361, 412 | walkers counted as two-wheeler/person | kept, noted |

Checked and **not** flagged: 239 (looked blurry in one frame but sharp all week). Parked vehicles were checked too: almost no boxes stay in the same place all week, so no correction needed.

### Step 2: External data (`02_external_data.ipynb`)
**In:** `cctv_info.csv` (coordinates) · **Out:** `output/02_external/`

| Source | Method | Details |
|---|---|---|
| **OpenStreetMap** (Overpass API) | API | 7 categories: mall, shop, restaurant (incl. cafe/fast food/bar), office, education, hospital/clinic, hotel. Counted within **500 m** of each camera. 18,688 POIs. |
| **Open-Meteo** (Historical Weather API) | API | Hourly precipitation, temperature, humidity, cloud cover, 25–31 Aug. Rain in Bangkok is local, so cameras are grouped into **~11 km grid cells** (5 cells), one series each. |
| **Wikipedia** "List of rapid transit stations in Bangkok" | **HTML scraping** (BeautifulSoup) + Wikipedia API for coordinates | 190 stations (BTS 59, MRT 107, SRT 13, ARL 8, MRL 2). |

**Decisions and why**
* The Wikipedia table uses full-URL links and cells spanning several rows (`rowspan`); the scraper expands those so every row has every column.
* **28 stations have no coordinates on Wikipedia** (mostly the Pink Line, but also Ha Yaek Lat Phrao, Bang Sue, Chatuchak, Tha Phra) → filled from **OpenStreetMap station data by name**, using the line to separate same-name stations (Hua Mak ARL vs Hua Mak Yellow). `coord_source` column says which source.
* **Rain threshold = 1 mm/h.** The weather model reports drizzle (≥0.2 mm/h) in ~50% of daytime hours, which is unrealistic. ≥1 mm/h is noticeable rain (~10–15% of hours). Also kept `rain_level` = none / light / rain.
* Nager.Date (public holidays) was dropped: no Thai public holidays in that week, so it adds nothing.
* All raw responses are cached in `raw/` → **keep this folder**, websites change over time.

### Step 3: Integration + features (`03_integration_features.ipynb`)
**In:** steps 1 + 2 · **Out:** `output/03_features/`

The most important idea of the project, **level vs shape**:
* Each camera sees the road from a different angle and distance, so **raw counts can't be compared between cameras** (8 lanes in view will always beat 2).
* **Shape** → `traffic_index` = vehicles in that hour ÷ **that camera's own median**. 1.0 = normal, 1.5 = 50% busier than usual. **Comparable across cameras.** Used for *when*.
* **Level** → `traffic_level` = mean vehicles in view. Biased by the view. Used for *where*, only for cameras with a usable view.

Other decisions:
* Images aggregated to **camera × date × hour** (≈6 images/hour); hours with < 3 valid images excluded before computing camera medians. The camera inventory records each exclusion count. Of 10,659 observed hours, 450 failed coverage and a further 510 came from poor views.
* Camera **1589 has no English name** in the course file (Thai แยกแม้นศรี) → named "Maen Si Intersection" and given its own site. Final: **100 cameras → 85 sites**. A check makes sure no camera is ever silently dropped.
* Site features: level, shape and mix use eligible observations. The map pin, POIs and rail details use one recorded camera position per site. The camera with the most eligible hours supplies the location, with ties resolved by lowest camera ID (`location_camera_id`). Poor-only sites retain metadata and have no traffic estimates. Weather joins use camera and local datetime. Missing precipitation has unknown rain status and drops out of rain comparisons.
* Step 3 uses deterministic aggregations.

### Step 4: EDA (`04_eda_insights.ipynb`)
Eight charts cover hourly and daily profiles, peaks, rain, POIs, weekend ratios, a traffic-level map and vehicle mix by site. The notebook derives findings from the data. Each daylight rainy camera-hour is compared with dry hours at the same camera, clock hour and day type. Repeated sites and weather cells limit inference.

### Step 5: Modeling (`05_modeling.ipynb`)

**A. Billboard Potential Score.** 81 usable sites. Each factor converted to a **percentile (0–1)** (robust to outliers like Bang Lamphu's 270 shops):

| Factor | From | Default weight |
|---|---|---|
| Traffic | traffic level (CCTV) | 40% |
| Commercial | shops, restaurants, malls ≤ 500 m | 30% |
| People | offices, schools, hospitals, hotels ≤ 500 m | 20% |
| Transit | closeness to station, stations ≤ 1 km | 10% |

Score = 100 × weighted sum.

**B. Sensitivity analysis.** The weights are a judgement call, so we draw **1,000 random weight sets** (Dirichlet(1,1,1,1)) and record how often each site is in the top 10 (`top10_share`) and its rank range (`rank_p10`–`rank_p90`). ≥70% = robust.

**C. Campaign presets.** Different weight sets per campaign: Mass awareness, Fashion & beauty, Food & beverage, Business/B2B, Automotive (adds car share).

**D. K-Means site types.** 9 standardised features: morning/midday/evening peak, weekend ratio, car share, two-wheeler share, commercial, offices, station closeness. The highest silhouette over k = 3–6 selects the fit. Each group gets a short name from rules on the cluster centres (lowest weekend ratio → *Weekday office corridor*, highest two-wheeler share → *Commercial & motorbike street*, highest car share → *Car commuter road*) plus a campaign fit. The automatic description (the two largest standardised centroid differences) is kept in `profile_description`. Current result: 46 Car commuter roads, 30 Commercial & motorbike streets, 5 Weekday office corridors. See `cluster_selection.csv` and `cluster_profiles.csv`.

**E. Random Forest.** Target: `traffic_index` per camera-hour. Features: only things known *without* a camera (time, weather, POIs, stations); the cluster label is **not** used (leakage). **GroupKFold by site_id (5 folds)** holds co-located cameras together. The baseline uses training-fold hour/day-type means. Weather imputation is fitted on the training fold. `rf_oof_predictions.csv` records each held-out prediction and site fold. Importance is measured on held-out sites.

**F. Best hours.** Top-3 hours per site, weekday and weekend, 06:00–18:59 only (YOLO undercounts after dark).

All randomness: `RANDOM_STATE = 42`.

### Step 6: Campaign shortlist (`06_recommendations.py`)
Takes the top five sites for each campaign preset from `preset_rankings.csv` and adds the three best weekday and weekend hours → `app/data/campaign_shortlist.csv`. The dashboard's Campaign planner reads this file (checked 8 Dec: all 25 rows match the model's preset rankings).

### Step 7: Streamlit dashboard (`app/`)
**Run:** `/usr/local/bin/python3 -m pip install -r app/requirements.txt`, then `/usr/local/bin/python3 -m streamlit run app/app.py` from the project folder.

**Pages** (menu under the big "Bangkok Billboard Intelligence" title):

| Page | File | What it shows |
|---|---|---|
| **Conclusions** (opens first) | `app/conclusions.py` | **Top 5 sites first** (#1 is the biggest card: score, robustness, best weekday/weekend hours, nearest rail) → six key-number cards → four evidence charts: what makes up the top 10, site types on a street map, weekday vs weekend hourly traffic, busiest hour per camera |
| **Campaign planner** | `app/planner.py` | Pick a preset (or custom weights) → five sites with hours, on the map; CSV download |
| **Explore a site** | `app/explore.py` | Any of the 81 sites: score, robustness, hourly rhythm, vehicle mix, places within 500 m, location map. `?site=<id>` links straight to a site |
| **All charts** | `app/all_charts.py` + `app/insights_charts.py` | The nine analysis charts (teammate's work) and `findings.md` |

Shared code: `app/common.py` (data loading, colours, map, chart style). Theme: `.streamlit/config.toml`. Title and menu styling live in `app/app.py`.

**Design decisions and why**
* The dashboard shows **conclusions + evidence**; the **story** (question → data → method → findings) goes in the **slides**. An earlier 6-chapter "story" page was dropped for this reason.
* **Visual hierarchy:** the answer (top 5) comes first; the two most important findings (when, where) are in the accent colour, minor ones muted; ranks 6–10 are faded in the top-10 chart.
* **Removed on purpose:** the rain chart and the Random Forest chart (hard to read; both results stay as number cards and belong in the slides), the data-scope line, page emoji.
* **Every number is computed when the page loads** from `output/` and `app/data/`. No screenshots or typed-in results. Fixed method settings (40/30/20/10 weights, 1,000 weightings, 06:00–18:59 for best hours, 500 m radius) were checked against the notebooks.
* A design mock-up exists on claude.ai (Toa's account). It was **not** applied; the dashboard is the source of truth.

---

## 7. Results

The [EDA findings](output/04_eda/findings.md) report measured hourly peaks, matched rain comparisons, site traffic levels and vehicle mix. The [model summary](output/05_model/model_summary.md) reports the highest-scoring location, sensitivity to weights, cluster sizes and held-out-site results. Use the updated figures alongside those files for slides.

---

## 8. Data dictionary (most-used columns)

**`counts_clean.csv`** (1 row = 1 image)
| Column | Meaning |
|---|---|
| `camera_id`, `timestamp` | from the file name |
| `car`, `bus`, `truck` | YOLO counts after thresholds |
| `two_wheeler_or_person` | merged motorcycle + rider/person boxes |
| `total_vehicles` | sum of the four; NaN when frame invalid |
| `is_valid` | not blank and not frozen |
| `is_dark` | brightness < 50 |
| `brightness`, `contrast`, `sharpness`, `md5` | quality metrics |

**`hourly_features.csv`** (1 row = camera × date × hour)
| Column | Meaning |
|---|---|
| `total_vehicles` … | mean counts in that hour |
| `n_images`, `low_coverage` | valid images in the retained hour (at least 3) |
| `traffic_index` | hour ÷ camera median (**shape**, comparable across cameras) |
| `car_share`, `two_wheeler_share`, `heavy_share` | vehicle mix |
| `precip_mm`, `is_raining` (≥1 mm/h), `rain_level` | weather |
| `view_quality`, `usable_for_level` | from camera review |
| `n_shop` … `n_stations_1km` | location features |

**`site_features.csv`** (1 row = site)
| Column | Meaning |
|---|---|
| `traffic_level` | mean vehicles in view over usable cameras (**level**); NaN if only poor cameras |
| `peak_hour`, `peak_index` | busiest hour and how much busier than normal |
| `am_peak_index`, `pm_peak_index` | weekday 07–09 / 16–18 |
| `weekend_ratio` | weekend ÷ weekday traffic |
| `n_cameras`, `camera_ids` | cameras merged into the site |
| `view_quality` | review labels for eligible cameras, or poor for a poor-only site. camera_flags retains all labels |

**`recommendations.csv`** (final answer, 1 row = usable site)
| Column | Meaning |
|---|---|
| `traffic`, `commercial`, `people`, `transit`, `car` | factor percentiles 0–1 |
| `score`, `rank` | Potential Score (default weights) and rank |
| `top10_share`, `rank_p10`, `rank_p90` | robustness under 1,000 random weight sets |
| `site_type` | K-Means type |
| `best_hours_weekday`, `best_hours_weekend` | top-3 hours |

---

## 9. Limitations
* **One week** of data (25–31 Aug 2026); each weekday is a single day.
* Images only **06:00–21:00**, ~every 10 min.
* Counts are **vehicles in view**, which depends on the camera angle; not true traffic flow.
* Pretrained YOLO **misses many small/rear-facing motorbikes** in 352×288 frames and **sees less after dark** (the drop after 18:30 is partly a detection effect).
* 5 cameras unusable for location comparison (camera review).
* Potential Score weights are a judgement → mitigated by the sensitivity analysis.
* No billboard locations, prices or viewing angles → *potential* exposure only.
* Weather is a reanalysis model (~11 km grid), not a rain gauge at each camera.

---

## 10. How to run

```bash
pip install -r requirements.txt        # scikit-learn is pinned to 1.8.0: other versions split the Random Forest folds differently
```
* Use **Python 3.13** (`/usr/local/bin/python3` on Toa's Mac). Avoid Homebrew 3.15 and Apple's 3.9.
* Open the `Data Sci project` folder in VS Code and run notebooks **in order**. Each reads only the previous steps' `output/` files.
* **Step 1 needs a GPU** → Colab (*Runtime → T4 GPU*). Data path on Colab: `/content/drive/MyDrive/Proj data sci/cctv_images`. It resumes automatically if Colab disconnects. **Don't run it on the Mac GPU (MPS)**: it's ~9 s/image and loses detections.
* Steps 2–5 run on a laptop in minutes. Step 2 needs internet only the first time (cached in `raw/`).
* To change a decision (e.g. a camera flag), edit the input (e.g. `camera_review.csv`) and re-run from Step 3.

---

## 11. Use of generative AI (required by the course FAQ)
Claude (Anthropic) was used to:
* design the pipeline and write/debug the notebooks (all 5),
* diagnose problems (Mac GPU/NMS issue, Wikipedia scraping, missing station coordinates, camera 1589, the rain-confounding check),
* do a first-pass visual review of the 100 camera views (**to be confirmed by the team**),
* draft the README and this guide.

OpenAI Codex revised and executed Steps 3–5 against the saved inputs and verified the generated outputs. It also built and tested the Step 6 shortlist and the Step 7 dashboard. Claude reviewed the dashboard, fixed the hourly chart axis, redesigned the dashboard around the conclusions (Conclusions, Campaign planner, Explore a site, All charts), and on 8 Dec checked that every dashboard number is computed from the output files (it found and fixed the 39/36 vs 35/35 peak-count mismatch). Keep this section in the slides/report.

---

## 12. What's left: checklist

**Tue 8 Dec**
- [x] New dashboard merged into `main` (PR #4)
- [ ] 🔴 Teammates: `git pull`, restart Streamlit, click through every page
- [ ] Everyone: flip through `output/01_counts/review/review_sheet_1..4.jpg` and agree with the camera flags
- [x] Rerun Steps 3–5 from the saved datasets and verify outputs
- [x] Create campaign shortlists with the three highest-index weekday and weekend hours
- [x] Streamlit dashboard (`app/`): map, campaign planner (preset / weight sliders → top 5), site detail (hourly profile, vehicle mix, best hours), insights page
- [x] Dashboard redesigned (8 Dec): **Conclusions** (top 5 first, key numbers, evidence charts), **Campaign planner**, **Explore a site**, **All charts** (§6, Step 7)
- [x] Final check (8 Dec): every number computed from `output/`; peak counts aligned with `findings.md` (35/35)
- [ ] Slides carry the story (question → data + 3 sources → method → findings → recommendation); use **§0 Official numbers**; explain the Random Forest result and the rain check there
- [ ] Video demo (~4 min, **online** for the map, Streamlit restarted first): Conclusions page → 2–3 campaigns in the planner → Surasak in Explore a site
- [ ] Start slides

**Wed 9 Dec**
- [ ] Finish slides → export **PDF**
- [ ] Put the Gen AI disclosure (§11) in the slides
- [ ] Record the **15-min video**: ~2 min problem · 3 min data + 3 sources · 5 min the 4 components + pipeline diagram · 4 min dashboard demo · 1 min conclusion + limitations
- [ ] Upload to YouTube as **unlisted**

**Thu 10 Dec (deadline)**
- [ ] Google Drive folder: code, slides PDF, video link → share **"anyone with the link: viewer"**
- [ ] **Test the Drive and YouTube links in an incognito window** (unopenable = 0 points)
- [ ] Submit on MyCourseVille
- [ ] Post in Discord **#project-showroom** with a short description

---

## 13. FAQ for teammates
**The dashboard shows an error or old styling after I pulled.** Stop Streamlit (Ctrl + C) and start it again; Streamlit keeps old copies of imported files in memory.

**Which numbers go in the slides?** The ones in §0 "Official numbers". If a number in a draft differs, the files in `output/` win.

**Why aren't the images in GitHub?** 2 GB / 61k files: too big for git, not our data, and only step 1 needs them. Download from the course Drive.

**Can I re-count vehicles with different thresholds?** Yes, without YOLO: use `output/01_counts/detections_raw.parquet` and the `count_image()` function in notebook 1 (thresholds in `THRESH`).

**Why is camera X missing from the ranking?** It's a `poor` view (see `review/camera_review.csv`), or its site has only poor cameras.

**Why does traffic drop after 19:00?** Partly real, partly YOLO seeing less in the dark. Don't recommend evening slots from CCTV evidence alone.

**Why percentiles instead of min-max for the score?** Outliers (Bang Lamphu: 270 shops) would squash everyone else to near 0 under min-max.

**Why GroupKFold by site?** Multiple cameras can observe the same location. Grouping by site keeps them together and evaluates relative traffic on held-out sites during the observed week.

**Will I get the same numbers?** Yes: no randomness in steps 1–4 (except the 12 QA sample images, seeded), and seed 42 in step 5. Raw web data is cached. Tiny YOLO differences (±1 vehicle in rare frames) are possible only on different GPUs.
