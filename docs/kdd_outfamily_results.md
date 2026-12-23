# Protocol 16 results: out-of-family held-out test (P1.8)

Run: `scripts/run_kdd_ofam.py` (amendment 1 generator), 36 cells x 150 reps x 3 arms = 16,200 rows, seeds 99,000,000+. Analysis `scripts/analyze_kdd_ofam.py`, raw output `docs/kdd_outfamily_raw.txt`. HPP constants unchanged.

| quantity | HPP | DE-CuSum | HPP - DE (95% paired bootstrap) |
|---|---|---|---|
| later-episode detection (3 scenarios, 2,700 pairs) | 0.984 | 0.952 | +0.033 [+0.023, +0.042] |
| single-episode detection (harmful_burst, 900 pairs) | 0.986 | 0.950 | +0.036 [+0.021, +0.051] |
| benign-burst exhaustion at 10% budget (450 pairs) | 0.002 | 0.007 | -0.004 [-0.013, +0.004] |
| budget left at onset (later scenarios) | 0.766 | 0.764 | +0.003 [-0.002, +0.008] |

Validity (H-O4): 0 budget violations in 16,200 rows; 0 alarms before onset in 2,700 later-episode paths per arm; 0 alarms in 900 stable-null paths per arm.
Hypotheses as frozen: H-O1 met (lower bound > 0), H-O3 met (lower bound > -0.03; the interval is above 0), H-O4 met, H-O2 not resolved (both policies exhaust almost never on this generator, 0.2% vs 0.7%, so the interval cannot exclude 0; no gate moved). Calendar reserve: later-episode detection 0.996 (HPP - reserve -0.012 [-0.017, -0.007]), the longer horizon with a higher disagreement burst leaves it ample labels.
Reading: the generator is easier than the tuning families (detection near 0.95+ for every policy), so the test shows that HPP's constants transfer to a different horizon, disagreement scale, tariff law and delays without any loss and with a small gain, with budget preserved (0.77 left at onset). Per-delay later-episode gain: delay 60 +0.026, 250 +0.022, 500 +0.050.
