# Model results

* **Top site (default weights 40/30/20/10):** Surasak Intersection, score 89.4, a *Higher two-wheeler/person share / Higher commercial POIs*; in the top 10 under 100% of 1,000 random weight sets.
* **Robust picks** (top 10 under ≥70% of weight sets): Surasak Intersection, Soi Rang Nam On Phayathai Road, Bangkokbank Worachak Branch On Woracha, Silom-Naradhiwas Intersection, Entrance To Soi Convent On South Satho, Pra Tu Num Intersection, Soi Ratchaprarop 3 On Ratchaprarop Roa, Pathum Wan Intersection.
* **Site types (K-Means, k=3, silhouette 0.195):** 46 Higher car share / Lower office/education/health POIs, 30 Higher two-wheeler/person share / Higher commercial POIs, 5 Higher evening index / Lower weekend ratio.
* **Random Forest** (five held-out-site folds, 81 sites): R² 0.361 vs baseline 0.338. MAE 0.235 vs 0.236 in traffic-index units. The largest mean permutation importance is for hour (0.593 drop in R²).
* **Interpretation:** The score ranks potential exposure among surveyed sites. Camera field of view, night detection and pedestrian counts affect it. Billboard availability, sightlines, impressions and ROI are unknown. Weight sensitivity covers the choice of weights only.
* Weights, seeds and versions are in `rf_results.json`.
