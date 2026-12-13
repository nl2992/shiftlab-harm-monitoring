# Paper 3: pathwise harm budget

Status: algorithm track stopped at WP4 (evidenced NO-GO, 2026-12-13). No manuscript has been
drafted; [manuscript_outline.md](manuscript_outline.md) is the skeleton for a negative-result paper. See [the phase report](../../docs/pathwise_harm_budget/phase_report.md) and the
records it links.

Reproduce (CPU, about 30 minutes in total on 8 cores):

    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage wp1
    PYTHONPATH=src:. python scripts/run_pathwise_budget_prescreen.py
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage wp4
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage misaligned
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block g2dev --stage misaligned
    PYTHONPATH=src:. python scripts/check_pathwise_dilution.py
    PYTHONPATH=src:. python scripts/analyze_pathwise_budget.py outputs/pathwise_budget/<run>

## WP5 and WP6 (set up, not run)

Both are gated on WP4, which failed, so every command needs `--descriptive`; the flag is
recorded in each manifest and such results cannot reopen the gate. No `--frozen` configuration
met the freeze rule (charter A3.1); `raea_b40_k50` below is the best WP4 configuration.

    # WP5 null calibration (2,000 streams per cell, 4 null cells x 2 budgets), then the bound
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block null --stage null --frozen raea_b40_k50 --descriptive
    PYTHONPATH=src:. python scripts/analyze_pathwise_null.py outputs/pathwise_budget/null_null
    # One debug cycle only, on the fresh block
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block null_rerun --stage null --frozen raea_b40_k50 --descriptive
    # WP5 confirmation on the unopened seeds
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block confirm --stage confirm --frozen raea_b40_k50 --descriptive
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block g2confirm --stage confirm --frozen raea_b40_k50 --descriptive
    PYTHONPATH=src:. python scripts/analyze_pathwise_budget.py outputs/pathwise_budget/confirm_confirm

    # WP6: needs data/raw/eia/EBA.zip (with receipt) first
    PYTHONPATH=src:. python scripts/build_eia_paired_reserve.py
    PYTHONPATH=src:. python scripts/run_pathwise_budget_eia.py --frozen raea_b40_k50 --descriptive

The null stage took about 50 s for 20 streams per cell on 8 cores, so the 2,000-stream run
needs roughly 1.5 hours. Confirmation runs were not timed.
