# Protocol 7 results: Criteo attribution streams with recorded conversion timing (P1.7)
Panel: 40 campaigns x 5 replacement variants = 200 tasks, W = 7 days, benign prefix, SR engine, hard cap, budgets 5% and 10%, two label-timing modes (fixed maturity delay; actual recorded conversion timing), seeds 92.0M+. 20,384 rows (natural: 163 tasks x 2 and 37 tasks x 4 replications; 3,200 sign-flipped null paths per arm). Script `scripts/analyze_kdd_criteo.py`, raw `kdd_criteo_raw.txt`, archive `artifacts/kdd_raw/criteo_w7.csv.gz`. Full feedback at zero delay alarms on 0 of 200 tasks, so no detection claim is made (Amendment 3).

| quantity | result |
|---|---|
| H-K1 budget left at prefix end, HPP - DE-CuSum, 5% budget | +0.037 [+0.032,+0.047] (campaign cluster bootstrap) |
| same, 10% budget | +0.019 [+0.017,+0.022] |
| budget left (5% / 10%): HPP, DE, calendar reserve | 0.974 / 0.974, 0.937 / 0.955, 0.723 / 0.751 |
| H-K3 budget violations | 0 in 20,384 paths |
| false alarms on the prefix (natural) | 0/1,896 per arm (CP upper 0.0019) |
| alarms on sign-flipped null streams | 0/3,200 per arm (CP upper 0.0012) |
Results are identical under fixed and actual conversion timing (budget metrics). By variant HPP - DE budget left is +0.017 to +0.030 except the random scorer (-0.002). Natural-stream alarm rates after the prefix (descriptive): 0 under fixed timing; under actual timing HPP 0.104, DE 0.113, reserve 0.027 (alarms of a harm the zero-delay full-feedback monitor does not see; reported, not interpreted as detection).
Use in the paper: advertising streams with recorded conversion timing show HPP's budget preservation, hard-cap compliance and calibration; no detection claim.
