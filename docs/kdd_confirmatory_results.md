# Confirmatory results (seeds 73000000+, 300 paired reps per cell; protocol kdd_confirmatory_protocol.md)

## Descriptive regime map: detection (harmful_burst, strong) by family/budget

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.04 | 0.33 | 0.66 | 0.06 | 0.48 | 0.75 | 0.387 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.00 | 0.08 | 0.48 | 0.01 | 0.25 | 0.70 | 0.253 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.00 | 0.14 | 0.81 | 0.01 | 0.24 | 0.85 | 0.342 |
| de_cusum@mix | 0.25 | 0.48 | 0.60 | 0.28 | 0.59 | 0.67 | 0.477 |
| de_cusum@sr | 0.01 | 0.33 | 0.67 | 0.08 | 0.54 | 0.78 | 0.403 |
| fixed_reserve@sr | 0.06 | 0.44 | 0.91 | 0.10 | 0.54 | 0.94 | 0.498 |
| paced_gate@sr | 0.01 | 0.17 | 0.61 | 0.02 | 0.29 | 0.69 | 0.297 |
| paced_gate@mix | 0.00 | 0.00 | 0.07 | 0.00 | 0.01 | 0.12 | 0.034 |
| fixed_gate@mix | 0.00 | 0.00 | 0.29 | 0.00 | 0.01 | 0.37 | 0.111 |
| uniform_ht@mix | 0.02 | 0.04 | 0.05 | 0.01 | 0.03 | 0.09 | 0.039 |
| full_feedback@mix | 0.55 | 0.50 | 0.52 | 0.62 | 0.64 | 0.66 | 0.582 |

## budget exhaustion on benign bursts

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.22 | 0.08 | 0.00 | 0.26 | 0.07 | 0.00 | 0.106 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.02 | 0.011 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.63 | 0.48 | 0.02 | 0.63 | 0.39 | 0.03 | 0.363 |
| de_cusum@mix | 0.16 | 0.04 | 0.00 | 0.13 | 0.05 | 0.00 | 0.062 |
| de_cusum@sr | 0.31 | 0.13 | 0.01 | 0.33 | 0.16 | 0.02 | 0.159 |
| fixed_reserve@sr | 1.00 | 1.00 | 0.68 | 1.00 | 1.00 | 0.50 | 0.862 |
| paced_gate@sr | 0.95 | 0.38 | 0.00 | 0.92 | 0.30 | 0.00 | 0.426 |
| paced_gate@mix | 0.95 | 0.38 | 0.00 | 0.91 | 0.30 | 0.00 | 0.424 |
| fixed_gate@mix | 1.00 | 1.00 | 1.00 | 0.99 | 0.99 | 0.94 | 0.988 |
| uniform_ht@mix | 0.54 | 0.48 | 0.51 | 0.56 | 0.48 | 0.52 | 0.516 |
| full_feedback@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |

## false alarms, benign burst

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| de_cusum@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.002 |
| de_cusum@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| fixed_reserve@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| paced_gate@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| paced_gate@mix | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.002 |
| fixed_gate@mix | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.002 |
| uniform_ht@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| full_feedback@mix | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.003 |

## false alarms, stable null

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| de_cusum@mix | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.002 |
| de_cusum@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| fixed_reserve@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| paced_gate@sr | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| paced_gate@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| fixed_gate@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| uniform_ht@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |
| full_feedback@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.001 |

## detection, silent deterioration

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.81 | 0.79 | 0.81 | 0.81 | 0.78 | 0.80 | 0.801 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.97 | 1.00 | 1.00 | 0.90 | 0.96 | 0.97 | 0.966 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.99 | 1.00 | 1.00 | 0.91 | 0.96 | 0.97 | 0.972 |
| de_cusum@mix | 0.66 | 0.64 | 0.64 | 0.59 | 0.69 | 0.74 | 0.661 |
| de_cusum@sr | 0.75 | 0.79 | 0.81 | 0.70 | 0.78 | 0.81 | 0.773 |
| fixed_reserve@sr | 1.00 | 1.00 | 1.00 | 0.95 | 0.96 | 0.97 | 0.981 |
| paced_gate@sr | 0.99 | 1.00 | 1.00 | 0.94 | 0.96 | 0.97 | 0.976 |
| paced_gate@mix | 0.53 | 0.89 | 0.88 | 0.45 | 0.72 | 0.77 | 0.708 |
| fixed_gate@mix | 0.43 | 0.90 | 0.88 | 0.31 | 0.75 | 0.77 | 0.673 |
| uniform_ht@mix | 0.00 | 0.04 | 0.14 | 0.01 | 0.07 | 0.29 | 0.094 |
| full_feedback@mix | 0.84 | 0.90 | 0.88 | 0.74 | 0.76 | 0.77 | 0.817 |

## detection, transient harmful burst

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 | mean |
|---|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr | 0.00 | 0.02 | 0.05 | 0.00 | 0.06 | 0.10 | 0.037 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0@sr | 0.00 | 0.01 | 0.07 | 0.00 | 0.04 | 0.15 | 0.047 |
| v3|d=0.2|fc=slow|k=2.0@sr | 0.00 | 0.00 | 0.08 | 0.00 | 0.01 | 0.15 | 0.039 |
| de_cusum@mix | 0.10 | 0.11 | 0.15 | 0.12 | 0.20 | 0.17 | 0.143 |
| de_cusum@sr | 0.01 | 0.04 | 0.05 | 0.03 | 0.14 | 0.08 | 0.059 |
| fixed_reserve@sr | 0.01 | 0.09 | 0.13 | 0.03 | 0.25 | 0.20 | 0.117 |
| paced_gate@sr | 0.00 | 0.00 | 0.04 | 0.00 | 0.02 | 0.12 | 0.031 |
| paced_gate@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.000 |
| fixed_gate@mix | 0.00 | 0.01 | 0.01 | 0.00 | 0.01 | 0.02 | 0.008 |
| uniform_ht@mix | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.002 |
| full_feedback@mix | 0.01 | 0.01 | 0.01 | 0.03 | 0.04 | 0.02 | 0.021 |

## Gate evaluation (candidate V2 vs de_cusum@mix)

- C1(a) detection difference V2 - comparator, harmful_burst pooled: -0.091 (95% paired CI [-0.117, -0.064]); need >= +0.10 with lower bound > 0 -> NOT MET
- C1(a') censored-delay ratio comparator/V2 = 0.87 (need >= 1.5 at comparable detection) -> NOT MET
- C1(b) V2 mean coverage in harmful_burst cells = 0.998 (need >= 0.90) -> MET
- C1(c) hard-budget violations (spent > budget, capped arms): 0 -> MET
- **C1 overall: FAIL**
- C2 silent_deterioration: V2 - comparator +0.140 [+0.112, +0.166]; need lower bound > -0.03 -> MET
- C2 transient_harmful_burst: V2 - comparator -0.106 [-0.123, -0.088]; need lower bound > -0.03 -> NOT MET
- **C2 overall: FAIL**
- Highest pooled harmful-burst detection among all arms: full_feedback@mix (0.582); full feedback reference 0.582

## Disclosure and reading
- A 1-rep smoke run of the confirm stage touched seeds 73000000+1000*cell (rep 0 of each cell) before the full run; its output was not inspected and those streams are reproduced identically in the full run.
- **C1 FAILED and C2 FAILED on untouched seeds**, as recorded in advance (docs/kdd_candidate_decision.md). V2 loses to DE-CuSum@mix on pooled harmful-burst detection (-0.091, CI [-0.117, -0.064]) and on transient bursts (-0.106), although it wins on silent deterioration (+0.140). Budget violations: 0; false alarms near 0 everywhere (but see T1: family B nulls are marginal-only).
- Best capped arm on harmful bursts is the calendar fixed reserve (0.498) and DE-CuSum@mix (0.477); neither is proposed here. At r=20% the calendar reserve and V3 reach 0.91-0.94 / 0.81-0.85, but the reserve exhausts the budget on 50-100% of benign bursts (V3: up to 63% at 5% budget).
- Silent deterioration is solved by plain gating with the SR engine (paced@sr 0.976, fixed_reserve@sr 0.981, V1/V3 0.97) at the full 2400-event horizon; pausing arms are worse there (de_cusum@mix 0.661). No single arm dominates: pausing wins transient and low-budget bursts, a calendar reserve wins persistent bursts at high budgets, SR-gated pacing wins silent drift.
- Full feedback itself only reaches 0.582 on strong harmful bursts, consistent with the T2 information gap for the equal-weight stake engine.
