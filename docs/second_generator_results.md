# Second stream generator: results

Protocols: `second_generator_protocol.md` and `second_generator_condition_protocol.md`. Scripts:
`run_second_generator.py`, `precheck_second_generator.py`, `check_second_generator_harness.py`.
Exploratory; protocols were written before the corresponding runs but not committed beforehand.
Two test blocks of 100 streams per cell: first (seeds 64200000-64200099) and fresh
(64300000-64300099).

Alarm-time predictions, from pilot paths only, one file used for both blocks:
sha256 `d7a1ac717cac1735c61980f5a8b906122bc53660bcda79b4dc554aa651ce4fd8`, saved 2026-11-30 20:13 EST. An earlier file without setting J (sha256 `b0ab2750d889b674165c142a8ee577174aef1dc621b2d755fade0793488c7b10`, saved 2026-11-30 20:13 EST) was
replaced before any monitor ran; its G, H and I rows are identical.

## Summary

- Alarm-time rule: 24 of 24 claimed arm-cells met on each block (gated 9 of 9, uniform 15 of 15).
  22 of the 24 are non-detection claims; the two delay claims (J at 0.10 and 0.20) are met on both.
- Gated detection is at least uniform detection in all 16 harm cells on both blocks.
- Setting N raised no alarms. Before onset, gated HT alarmed on at most 2 of 100 streams in a cell on
  the first block (streams 64200078 and 64200090, shared by H and J, which have the same pre-onset
  events) and on none on the fresh block. This is a 100-stream check, not a calibration; the
  pre-onset excess at `tau` 0.40 is close to the tolerance.
- Gain: less tight than on the first generator. Per-stream stake: within 15% of `q/r` in 11 of 16
  cells, then 4 of 16. One stake per cell: 6 of 16, then 9 of 16. The measured per-stream ratio is
  below `q/r` in 23 of the 32 cell-blocks, and in all 16 fresh cells. Blocks differ by more than
  the within-block intervals in several cells, so 100 streams per cell do not pin the ratio down
  here. The full growth calculation on the pilot paths agrees with `q/r` within 2%, so it does not
  account for the gap.

## Test of a condition (not met)

After the first block, the per-stream gain looked tight exactly where the gated arm was predicted to
alarm within the window (9 of 9). This was written down and tested on the fresh block with a pre-stated
bar of 8 of 9. Result: 4 of 9. The condition is not supported and the paper does not claim it.

## Growth ratio

95% bootstrap intervals; `out` marks more than 15% from `q/r`. `q/r` shown for the first block.

| Setting | r | q/r | Per-stream, first | Per-stream, fresh | One stake, first | One stake, fresh |
|---|---|---|---|---|---|---|
| G | 0.02 | 10.07 | 8.41 (6.61-11.15) out | 6.65 (5.26-8.66) out | 13.81 (8.77-29.02) out | 8.52 (6.17-13.39) out |
| G | 0.05 | 10.07 | 11.22 (8.99-14.72) | 7.83 (6.62-9.50) out | 15.13 (10.88-24.74) out | 8.82 (7.15-11.47) |
| G | 0.10 | 10.00 | 10.07 (8.59-11.97) | 8.04 (7.07-9.25) out | 10.92 (9.08-13.53) | 8.48 (7.32-10.04) out |
| G | 0.20 | 5.00 | 5.47 (4.90-6.18) | 4.56 (4.12-5.10) | 5.73 (5.05-6.62) | 4.67 (4.18-5.26) |
| H | 0.02 | 8.39 | 4.99 (3.68-7.04) out | 5.07 (3.97-6.67) out | 9.57 (4.66-23.14) | 8.41 (4.94-17.57) |
| H | 0.05 | 8.39 | 7.29 (5.74-9.54) | 5.11 (4.12-6.54) out | 12.37 (7.78-19.76) out | 6.33 (4.66-9.74) out |
| H | 0.10 | 8.39 | 8.83 (7.46-10.69) | 6.00 (4.96-7.42) out | 12.21 (9.25-15.21) out | 7.75 (5.78-11.22) |
| H | 0.20 | 5.00 | 5.14 (4.50-5.97) | 4.01 (3.46-4.70) out | 5.99 (4.90-7.18) out | 4.39 (3.63-5.50) |
| I | 0.02 | 13.02 | 3.98 (2.85-5.73) out | 4.78 (3.49-6.79) out | not identified | 8.08 (4.06-24.56) out |
| I | 0.05 | 13.02 | 6.13 (4.49-9.10) out | 4.86 (3.82-6.43) out | not identified | 9.31 (5.32-16.67) out |
| I | 0.10 | 10.00 | 6.68 (4.99-9.50) out | 5.01 (3.91-6.69) out | 11.58 (7.62-21.66) out | 8.33 (5.94-12.99) out |
| I | 0.20 | 5.00 | 4.72 (3.80-5.99) | 3.16 (2.58-3.99) out | 7.10 (5.08-10.99) out | 4.21 (3.37-5.54) out |
| J | 0.02 | 8.39 | 8.64 (6.94-11.08) | 6.91 (5.76-8.52) out | 10.88 (8.09-16.19) out | 7.81 (6.24-10.43) |
| J | 0.05 | 8.39 | 9.49 (8.20-11.18) | 7.62 (6.61-8.95) | 9.98 (8.49-12.14) out | 7.87 (6.75-9.40) |
| J | 0.10 | 8.39 | 8.80 (8.03-9.72) | 7.80 (7.09-8.63) | 8.84 (8.06-9.80) | 7.84 (7.12-8.71) |
| J | 0.20 | 5.00 | 5.21 (4.87-5.60) | 4.81 (4.51-5.15) | 5.21 (4.87-5.61) | 4.81 (4.51-5.16) |

## Detection (gated / uniform)

| Setting | r | Block | Detection | Labels | Alarms before onset |
|---|---|---|---|---|---|
| G | 0.02 | first | 0.13 / 0.00 | 46 / 44 | 0 / 0 |
| G | 0.02 | fresh | 0.21 / 0.00 | 46 / 45 | 0 / 0 |
| G | 0.05 | first | 0.50 / 0.00 | 118 / 115 | 0 / 0 |
| G | 0.05 | fresh | 0.58 / 0.00 | 118 / 115 | 0 / 0 |
| G | 0.10 | first | 0.93 / 0.07 | 223 / 233 | 0 / 0 |
| G | 0.10 | fresh | 0.94 / 0.06 | 223 / 233 | 0 / 0 |
| G | 0.20 | first | 0.93 / 0.15 | 239 / 471 | 0 / 0 |
| G | 0.20 | fresh | 0.95 / 0.24 | 238 / 471 | 0 / 0 |
| H | 0.02 | first | 0.08 / 0.00 | 46 / 44 | 0 / 0 |
| H | 0.02 | fresh | 0.10 / 0.00 | 46 / 45 | 0 / 0 |
| H | 0.05 | first | 0.26 / 0.01 | 118 / 115 | 0 / 0 |
| H | 0.05 | fresh | 0.26 / 0.01 | 118 / 115 | 0 / 0 |
| H | 0.10 | first | 0.73 / 0.03 | 237 / 233 | 1 / 0 |
| H | 0.10 | fresh | 0.69 / 0.07 | 237 / 233 | 0 / 0 |
| H | 0.20 | first | 0.75 / 0.10 | 288 / 471 | 2 / 0 |
| H | 0.20 | fresh | 0.81 / 0.17 | 287 / 471 | 0 / 0 |
| I | 0.02 | first | 0.00 / 0.00 | 46 / 44 | 0 / 0 |
| I | 0.02 | fresh | 0.01 / 0.00 | 46 / 45 | 0 / 0 |
| I | 0.05 | first | 0.00 / 0.00 | 119 / 115 | 0 / 0 |
| I | 0.05 | fresh | 0.00 / 0.00 | 119 / 115 | 0 / 0 |
| I | 0.10 | first | 0.05 / 0.01 | 183 / 233 | 0 / 0 |
| I | 0.10 | fresh | 0.02 / 0.01 | 182 / 233 | 0 / 0 |
| I | 0.20 | first | 0.05 / 0.00 | 185 / 471 | 0 / 0 |
| I | 0.20 | fresh | 0.02 / 0.02 | 184 / 471 | 0 / 0 |
| J | 0.02 | first | 0.45 / 0.00 | 46 / 44 | 0 / 0 |
| J | 0.02 | fresh | 0.57 / 0.00 | 46 / 45 | 0 / 0 |
| J | 0.05 | first | 0.95 / 0.01 | 118 / 115 | 0 / 0 |
| J | 0.05 | fresh | 1.00 / 0.09 | 118 / 115 | 0 / 0 |
| J | 0.10 | first | 0.99 / 0.18 | 237 / 233 | 1 / 0 |
| J | 0.10 | fresh | 1.00 / 0.27 | 237 / 233 | 0 / 0 |
| J | 0.20 | first | 0.98 / 0.65 | 288 / 471 | 2 / 0 |
| J | 0.20 | fresh | 1.00 / 0.71 | 287 / 471 | 0 / 0 |
| N | 0.02 | first | 0.00 / 0.00 | 46 / 44 | 0 / 0 |
| N | 0.02 | fresh | 0.00 / 0.00 | 46 / 45 | 0 / 0 |
| N | 0.05 | first | 0.00 / 0.00 | 118 / 115 | 0 / 0 |
| N | 0.05 | fresh | 0.00 / 0.00 | 118 / 115 | 0 / 0 |
| N | 0.10 | first | 0.00 / 0.00 | 223 / 233 | 0 / 0 |
| N | 0.10 | fresh | 0.00 / 0.00 | 223 / 233 | 0 / 0 |
| N | 0.20 | first | 0.00 / 0.00 | 239 / 471 | 0 / 0 |
| N | 0.20 | fresh | 0.00 / 0.00 | 238 / 471 | 0 / 0 |

## Alarm time

| Setting | r | Arm | Predicted T | Detection, first | Median delay, first | Reading, first | Detection, fresh | Median delay, fresh | Reading, fresh |
|---|---|---|---|---|---|---|---|---|---|
| G | 0.02 | gated_ht_paced | 2728 | 0.13 | 1600 | met | 0.21 | 1600 | met |
| G | 0.02 | uniform_ht | 19837 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| G | 0.05 | gated_ht_paced | 1532 | 0.50 | 1558 | no claim | 0.58 | 1336 | no claim |
| G | 0.05 | uniform_ht | 8479 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| G | 0.10 | gated_ht_paced | 1069 | 0.93 | 1035 | no claim | 0.94 | 1046 | no claim |
| G | 0.10 | uniform_ht | 4684 | 0.07 | 1600 | met | 0.06 | 1600 | met |
| G | 0.20 | gated_ht_paced | 1069 | 0.93 | 1037 | no claim | 0.95 | 1028 | no claim |
| G | 0.20 | uniform_ht | 2768 | 0.15 | 1600 | met | 0.24 | 1600 | met |
| H | 0.02 | gated_ht_paced | 4508 | 0.08 | 1600 | met | 0.10 | 1600 | met |
| H | 0.02 | uniform_ht | 30993 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| H | 0.05 | gated_ht_paced | 2239 | 0.26 | 1600 | met | 0.26 | 1600 | met |
| H | 0.05 | uniform_ht | 13019 | 0.01 | 1600 | met | 0.01 | 1600 | met |
| H | 0.10 | gated_ht_paced | 1398 | 0.73 | 1176 | no claim | 0.69 | 1366 | no claim |
| H | 0.10 | uniform_ht | 7001 | 0.03 | 1600 | met | 0.07 | 1600 | met |
| H | 0.20 | gated_ht_paced | 1266 | 0.75 | 1096 | no claim | 0.81 | 1274 | no claim |
| H | 0.20 | uniform_ht | 3943 | 0.10 | 1600 | met | 0.17 | 1600 | met |
| I | 0.02 | gated_ht_paced | 8805 | 0.00 | 1600 | met | 0.01 | 1600 | met |
| I | 0.02 | uniform_ht | 89307 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| I | 0.05 | gated_ht_paced | 4669 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| I | 0.05 | uniform_ht | 37138 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| I | 0.10 | gated_ht_paced | 3691 | 0.05 | 1600 | met | 0.02 | 1600 | met |
| I | 0.10 | uniform_ht | 19701 | 0.01 | 1600 | met | 0.01 | 1600 | met |
| I | 0.20 | gated_ht_paced | 3691 | 0.05 | 1600 | met | 0.02 | 1600 | met |
| I | 0.20 | uniform_ht | 10927 | 0.00 | 1600 | met | 0.02 | 1600 | met |
| J | 0.02 | gated_ht_paced | 1560 | 0.45 | 1600 | no claim | 0.57 | 1364 | no claim |
| J | 0.02 | uniform_ht | 10206 | 0.00 | 1600 | met | 0.00 | 1600 | met |
| J | 0.05 | gated_ht_paced | 845 | 0.95 | 804 | no claim | 1.00 | 735 | no claim |
| J | 0.05 | uniform_ht | 4329 | 0.01 | 1600 | met | 0.09 | 1600 | met |
| J | 0.10 | gated_ht_paced | 577 | 0.99 | 499 | met | 1.00 | 560 | met |
| J | 0.10 | uniform_ht | 2367 | 0.18 | 1600 | met | 0.27 | 1600 | met |
| J | 0.20 | gated_ht_paced | 531 | 0.98 | 500 | met | 1.00 | 500 | met |
| J | 0.20 | uniform_ht | 1382 | 0.65 | 1252 | no claim | 0.71 | 1154 | no claim |
