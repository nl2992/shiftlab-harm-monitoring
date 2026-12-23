# Protocol 18 results: random-delay confirmation (ARIS Opus round 1, item 3)
57,600 paths (192 cells x 100 reps x 3 arms), seeds 99.1M+, geometric / bursty / tariff-dependent delays (mean 25, 100), families A and C, budgets 10/20%, both processing orders; 0 budget violations. Raw: `kdd_randdelay_raw.txt`; archive `artifacts/kdd_raw/randdelay.csv.gz`.
HPP minus DE-CuSum, paired bootstrap 95%:
| quantity | A, event | C, event | A, reveal | C, reveal |
|---|---|---|---|---|
| H-D1 later-episode detection | +.083 [+.056,+.109] | +.120 [+.092,+.148] | +.145 [+.115,+.175] | +.158 [+.128,+.188] |
| H-D2 single-episode detection | -.030 [-.056,-.005] | -.036 [-.060,-.012] | +.028 [-.002,+.058] | -.008 [-.037,+.021] |
| H-D3 first-episode detection | -.013 [-.026,-.002] | -.031 [-.045,-.017] | -.012 [-.028,+.005] | -.015 [-.035,+.005] |
| H-D4 benign exhaustion (10%) | -.410 [-.452,-.368] | -.370 [-.412,-.327] | -.315 [-.358,-.272] | -.163 [-.205,-.122] |
Frozen gates (event order): H-D1 met in both families; H-D4 met in both; H-D3 met on family A (lower bound -0.026 > -0.03), not on C (-0.045); H-D2 not met on either family (lower bounds -0.056, -0.060); H-D5: 0 violations; pre-onset alarms in the later/single/first-episode scenarios: hpp 1/14,400, fixed_reserve 1/14,400, DE 0/14,400. No gate was moved.
Per delay mechanism (event order, later episode): geometric mean 25 +.150, mean 100 -.023 [-.060,+.015]; bursty +.185 / +.048; tariff +.168 / +.080 (the advantage shrinks as the mean delay approaches 100 events, as in the constant-delay confirmation).
Reading: under random delays in the order the validity theorem covers, HPP's later-episode and exhaustion advantages are confirmed on both families; the price of preservation is 3.0 / 3.6 points of single-episode detection and 1.3 / 3.1 points of first-episode detection in event order, near zero in reveal order.
