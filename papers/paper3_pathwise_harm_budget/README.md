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

## WP5 and WP6 (descriptive only)

The null stage and the EIA replay have been run descriptively: see
[wp5_wp6_descriptive.md](../../docs/pathwise_harm_budget/wp5_wp6_descriptive.md). The
`null_rerun`, `confirm` and `g2confirm` blocks are unopened.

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

    # WP6: needs data/raw/eia/EBA.zip (with receipt) first. The registered builder accepts only
    # the 2026-10-20 snapshot; a fresh download goes through the snapshot builder.
    PYTHONPATH=src:. python scripts/build_eia_paired_reserve_snapshot.py outputs/eia_paired_reserve_<date>
    PYTHONPATH=src:. python scripts/run_pathwise_budget_eia.py --frozen raea_b40_k50 --descriptive --streams-dir outputs/eia_paired_reserve_<date>

The 2,000-stream null stage took 25 minutes on 9 workers; the EIA build and replay take a few
minutes. Confirmation runs were not timed.
