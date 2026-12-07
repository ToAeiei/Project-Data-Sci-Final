# Model results

* **Top site (default weights 40/30/20/10):** Surasak Intersection, score 89.4, a *Commercial & transit hub*; in the top 10 under 99% of 1,000 random weight sets.
* **Robust picks** (top 10 under ≥70% of weight sets): Surasak Intersection, Silom-Naradhiwas Intersection, Soi Rang Nam On Phayathai Road, Bangkokbank Worachak Branch On Woracha, Entrance To Soi Convent On South Satho, Pra Tu Num Intersection, Soi Ratchaprarop 3 On Ratchaprarop Roa, Pathum Wan Intersection.
* **Site types (K-Means, k=4):** 41 Car commuter arterial, 22 Commercial & transit hub, 13 Motorbike-heavy local road, 5 Weekday office corridor.
* **Random Forest** (unseen cameras): R² 0.38 vs baseline 0.36; time of day is by far the most important feature.
* Weights, seeds and versions are in `rf_results.json`.
