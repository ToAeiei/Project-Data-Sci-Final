# EDA findings

1. Weekday traffic has two rush hours: 1.24× normal at 07–09 and 1.26× at 16–18; the single busiest hour is 17:00 (1.38×).
2. Weekends are 24% quieter overall and peak once around 12:00 (1.12×); weekend mornings at 07:00 are only 0.66× normal.
3. Wednesday is the busiest day (1.13×) and Sunday the quietest (0.79×). Caveat: one week of data, so each weekday is a single day.
4. Roads peak at different times: 37 cameras are busiest at 07–09 (inbound commute) and 34 at 16–18 (outbound), so the best time slot must be chosen per billboard, not city-wide.
5. Rain barely changes traffic volume (-2.9% at the same camera and hour, statistically significant but small). A naive comparison suggests fewer motorbikes in rain (28% → 25%), but at the same camera and hour the share is unchanged (25.6% vs 25.6%, p = 0.98): the naive drop is confounding, because rain falls more at times and places that have fewer motorbikes anyway.
6. Heavy traffic and commercial activity are different things (ρ = 0.15): the most commercial areas (Bang Lamphu Intersection and Sao Chingcha Intersection) are walking-scale old-town streets with modest vehicle counts. This is why the Potential Score combines traffic with location data instead of using vehicle counts alone.
7. Weekend audiences differ by area: Footbridge Near Soi Narathiwas 20 On Narathiwas Road keeps only 20% of its weekday traffic, while Sao Chingcha Intersection gets 114%; weekday-only campaigns fit the first kind, weekend/leisure campaigns the second.

**Limitations:** one week of data (25–31 Aug 2026); images only 06:00–21:00; vehicle counts are 'vehicles in view' (depends on camera angle), not true flow; YOLO undercounts small motorbikes and sees less after dark.
