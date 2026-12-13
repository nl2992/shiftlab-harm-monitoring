# Paper 3: pathwise harm budget

Status: algorithm track stopped at WP4 (evidenced NO-GO, 2026-12-13). No manuscript has been
drafted. See [the phase report](../../docs/pathwise_harm_budget/phase_report.md) and the
records it links.

Reproduce (CPU, about 30 minutes in total on 8 cores):

    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage wp1
    PYTHONPATH=src:. python scripts/run_pathwise_budget_prescreen.py
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage wp4
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block dev --stage misaligned
    PYTHONPATH=src:. python scripts/run_pathwise_budget_grid.py --block g2dev --stage misaligned
    PYTHONPATH=src:. python scripts/check_pathwise_dilution.py
    PYTHONPATH=src:. python scripts/analyze_pathwise_budget.py outputs/pathwise_budget/<run>
