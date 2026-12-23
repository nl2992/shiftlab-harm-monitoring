# Protocol 19 results: planted-harm detection on Criteo streams (ARIS Opus round 1, item 5)
4,800 runs (200 tasks x 4 reps x 2 budgets x 3 arms), seeds 99.7M+, recorded conversion timing, benign prefix then a planted harmful burst (synthetic, strong-harm law of the benchmark, first Lb natural events). 0 budget violations, 0 pre-onset alarms. Raw `kdd_criteo_plant_raw.txt`, archive `artifacts/kdd_raw/criteo_plant.csv.gz`.
| detection after the prefix | HPP | DE-CuSum | calendar reserve | HPP - DE [campaign-cluster 95%] | HPP - reserve |
|---|---|---|---|---|---|
| 5% budget | 0.266 | 0.404 | 0.089 | -0.138 [-0.205,-0.074] | +0.178 [+0.108,+0.254] |
| 10% budget | 0.441 | 0.472 | 0.210 | -0.031 [-0.078,+0.009] | +0.231 [+0.154,+0.316] |
| pooled | | | | -0.084 [-0.138,-0.038] | +0.204 [+0.134,+0.283] |
Budget left at the prefix end (5% / 10%): HPP 0.974 / 0.974, DE 0.934 / 0.954, reserve 0.712 / 0.743; the budget is exhausted at some point in 0.461 / 0.260 of HPP runs against 0.905 / 0.755 for DE.
Frozen hypothesis H-P1 (hpp - de lower bound > 0): NOT met. H-P2 met. Reading: on these low-pressure advertising streams the benign prefix leaves DE-CuSum 0.93-0.95 of its budget, so preservation has little to add, and the harm is planted at the first natural event, an early-episode setting where pacing is the price (regime R4, rationing at the 5% budget). At the 10% budget HPP is level with DE-CuSum (interval includes 0) and above the calendar reserve at both budgets. No gate was moved.
