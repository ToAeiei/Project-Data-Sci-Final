# Billboard locations and timing

Surasak Intersection ranks first at 89.4/100 with the default weights (40% traffic, 30% commercial, 20% people, 10% transit). It makes the top ten in 995 of the 1,000 weight combinations tested.

## Which sites stay near the top?

8 sites appear in the top ten in at least 70% of the trials:

- Surasak Intersection
- Footbridge Near Soi Rang Nam On Phayathai Road
- Silom-Naradhiwas Intersection
- In Front Of Bangkokbank Worachak Branch On Worachak Road
- Footbridge Near Entrance To Soi Convent On South Sathorn Road
- Pra Tu Num Intersection
- Footbridge Near Soi Ratchaprarop 3 On Ratchaprarop Road
- Pathum Wan Intersection

## How do the sites differ?

K-Means selected 3 groups. Its silhouette score was 0.196 on a scale from −1 to 1. Each group has a short name plus the two features that most separate it from the average site.

- **Car commuter road** (46 sites): Higher car share / Lower office/education/health POIs. Suits automotive, insurance, property and audio streaming (mostly people in cars).
- **Commercial & motorbike street** (30 sites): Higher two-wheeler/person share / Higher commercial POIs. Suits fashion, beauty, food & drink and mass-market brands (many shops, more two-wheelers and pedestrians).
- **Weekday office corridor** (5 sites): Higher evening index / Lower weekend ratio. Suits B2B, finance, careers and other weekday-only campaigns (strong evening peak, quiet at weekends).

## Can the model estimate traffic at another intersection?

The five test folds hold out whole sites, including every camera at each intersection. Across 81 sites, the forest scored 0.361 R² and the hourly baseline scored 0.338. Their mean absolute errors were 0.235 and 0.236 in traffic-index units. Shuffling hour reduced the forest's R² by 0.593 on average, the largest drop among the predictors.

The ranking can guide a shortlist. A wide camera view can include more lanes, and some pedestrians appear in the two-wheeler count. Detection also drops after dark. A site visit would still be needed to confirm that a billboard is available and visible from the road. Actual impressions, costs and returns are outside this dataset.

`rf_results.json` records the weights, random seed and software versions.
