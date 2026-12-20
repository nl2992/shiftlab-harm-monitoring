Raw per-path run outputs (gzip CSV) behind docs/kdd_*_results.md. Restore with `gunzip -c X.csv.gz > outputs/kdd_val/X.csv`, then run the matching scripts/analyze_kdd_*.py.
Reproduction check (S3): `scripts/run_kdd_validation.py confirm <out> 8` reproduces the first 8 reps of every confirm.csv cell exactly (2640 rows, 0 mismatches); analyze_kdd_confirm.py regenerates docs/kdd_confirmatory_results.md numerics identically (the appended disclosure section is hand-written).
conf_smoke.csv (the 1-rep smoke run) is omitted.
