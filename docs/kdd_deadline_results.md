# U07 deadline and operational metrics (2026-12-20)
Source: corrected protocol-4 archive (`artifacts/kdd_raw/hpp.csv.gz`, 89.4M seeds), delays 25/100/200, budgets 10% and 20%; harm persists to the end of the horizon in these scenarios. Paired percentile bootstrap, 10,000 resamples; raw output `docs/kdd_deadline_raw.txt`; script `scripts/analyze_kdd_deadline.py`. Excess cost is the sum of (C_t - eps)+ from onset to the alarm (or the horizon), computed from the regenerated streams.

| hpp minus de | A, later episode | C, later episode | A, single burst | C, single burst |
|---|---|---|---|---|
| detection by horizon | +0.116 | +0.104 | +0.042 | +0.019 |
| detection within 400 events | +0.008 [+0.003,+0.013] | +0.010 [+0.003,+0.017] | +0.006 | +0.003 |
| detection within 800 events | +0.067 [+0.056,+0.079] | +0.044 [+0.031,+0.057] | -0.033 [-0.049,-0.018] | -0.068 [-0.093,-0.043] |
| restricted mean detection time (events) | -17.1 [-22.1,-12.1] | -16.5 [-22.5,-10.5] | +34.2 [+23.1,+45.8] | +65.0 [+48.0,+81.8] |
| excess cost before the alarm | -6.1 [-8.5,-3.7] | -8.6 [-11.9,-5.3] | +20.1 [+13.6,+26.7] | +36.3 [+27.1,+45.4] |
| budget at onset | +0.192 | +0.198 | +0.015 | +0.018 |

Within 200 events no arm detects at these delays (0.001 for every arm). hpp vs V2 on later episodes: detection within 800 events and excess favour hpp in the same direction (see raw file).

Reading: after benign bursts, preserved budget moves detection earlier on average (restricted mean detection time -17 events) and lowers the harm accumulated before the alarm. On a single harmful burst with a fresh budget, pacing buys labels more slowly: eventual detection is +4.2 / +1.9 points but detection by 800 events is 3.3 / 6.8 points lower and the pre-alarm excess is higher by 20 / 36 units (about 4% and 8% of the DE-CuSum pre-alarm excess). The result is a scoped frontier: hpp for settings with repeated benign changes; DE-CuSum-style pausing for settings with one early regression and no benign history.
