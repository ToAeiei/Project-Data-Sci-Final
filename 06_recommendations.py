"""Build the campaign planner's shortlist from the saved Step 5 rankings."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "output/05_model"
DEST = ROOT / "app/data/campaign_shortlist.csv"


def build_shortlist():
    ranked = pd.read_csv(MODEL / "preset_rankings.csv")
    sites = pd.read_csv(MODEL / "recommendations.csv")
    hours = pd.read_csv(MODEL / "best_hours.csv").pivot(
        index="site_id", columns="day_type", values="best_hours"
    )
    if set(hours.index) != set(sites.site_id):
        raise ValueError("The timing table and the eligible site list differ.")
    for column in ["weekday", "weekend"]:
        for value in hours[column]:
            slots = value.split(", ")
            daylight = {f"{h:02}:00" for h in range(6, 19)}
            if len(slots) != 3 or len(set(slots)) != 3 or not set(slots) <= daylight:
                raise ValueError(f"Invalid {column} hours: {value}")
    shortlist = ranked.loc[ranked["rank"].le(5), ["preset", "rank", "site_id", "score"]]
    for _, group in shortlist.groupby("preset"):
        if sorted(group["rank"]) != list(range(1, 6)) or group.site_id.nunique() != 5:
            raise ValueError("Expected five distinct ranked sites for each campaign.")
    if shortlist.preset.nunique() != 5 or not shortlist.site_id.isin(sites.site_id).all():
        raise ValueError("Unexpected campaign or site coverage.")
    shortlist = shortlist.merge(sites[["site_id", "site_name"]], validate="many_to_one")
    return shortlist.join(hours.add_prefix("best_hours_"), on="site_id", validate="many_to_one")


if __name__ == "__main__":
    result = build_shortlist()
    DEST.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(DEST, index=False)
    print(f"Wrote {len(result)} recommendations to {DEST.relative_to(ROOT)}")
