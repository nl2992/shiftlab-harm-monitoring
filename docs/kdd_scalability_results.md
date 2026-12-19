# C6 scalability results (protocol kdd_scalability_protocol.md)

Table: `kdd_scalability_summary.csv` (one fresh process per arm x horizon, stop_at_alarm = False, single stream, machine load average ~8.4-9.6 from other jobs, so absolute times are indicative). Pure-Python single-thread implementation.

| arm | us/event at n = 1e4 / 1e5 / 1e6 | overhead vs fixed gating at 1e6 | p99 latency us at 1e6 | peak RSS MB at 1e6 |
|---|---|---|---|---|
| fixed_gate@mix | 2.9 / 3.5 / 3.4 | 1.0x | 5.1 | 149 |
| uniform_ht@mix | 3.5 / 3.7 / 3.5 | 1.0x | 4.9 | 165 |
| de_cusum@mix | 3.7 / 3.7 / 3.6 | 1.0x | 11.0 | 146 |
| fixed_reserve@sr | 12.9 / 12.0 / 11.8 | 3.4x | 25.2 | 154 |
| paced_gate@mix | 24.2 / 23.5 / 23.1 | 6.7x | 56.4 | 174 |
| paced_gate@sr | 30.4 / 30.1 / 31.0 | 9.0x | 75.9 | 175 |
| v2@sr (frozen candidate) | 55.4 / 54.3 / 54.5 | 15.8x | 142 | 165 |
| v3@sr | 77.3 / 79.2 / 73.3 | 21.3x | 573 | 173 |

Findings.
- Cost per event is flat in n for every arm (within noise), i.e. total time is linear: 10^6 events take 2-3 s for the cheap arms and 54 s (V2) to 73 s (V3) for the most expensive ones. Memory is O(n) only through the benchmark's own arrays and the latency stamps (37 MB at 1e4 to ~150-175 MB at 1e6); the monitors themselves keep O(1) state (fixed windows, 12 started components).
- Per-event latency (p50 / p99): 1-3 / 5-11 us for fixed gating, uniform HT and DE-CuSum; 51-59 / 140-570 us for V2 and V3 (V3 re-solves its price multiplier every 25 steps by bisection, causing its tail). Max gaps of milliseconds to tens of ms are dominated by garbage collection and the loaded machine.
- Overhead against fixed gating is 1.0x-1.3x for arms that skip most events (pausing, budget exhaustion shortens the processed stream) up to 15.8x for V2 and 21.3x for V3; these figures count only processed events (budget-exhausted arms stop early, see `processed` in the CSV). Most of the extra cost is the SR started mixture (12 components x 2 stakes per update, ~25 us) and the demand windows in pure Python; a vectorised or compiled implementation would shrink the constant but that was not tested.
- Detection versus horizon (single stream, no statistics; onset at 50% of the horizon): first alarms of the detecting arms come 601-3,770 events after onset at n = 1e4 (6-38% of the horizon), 1,860-22,372 at n = 1e5 (2-22%; the top end is uniform HT) and 867-154,371 at n = 1e6 (0.09-15%; the top end is uniform HT); fixed gating never alarms in this stream (it exhausts its budget), and the arms that exhaust the budget stop early. These single-stream numbers carry no accuracy claim.
- A bug found and fixed while running this item: the SR started-mixture engine overflowed `exp` once log-wealth exceeded ~709 on long post-alarm streams; it now uses log-sum-exp. The change is mathematically the identity, so earlier results stand up to rounding (alarm stopping prevents such wealth in earlier experiments).
