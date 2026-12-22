"""Protocol 11. Usage: tune OUT.csv [workers] | select TUNE.csv PICKS.json | eval PICKS.json OUT.csv [workers]."""
import sys
sys.path.insert(0, "scripts")
import run_kdd_baselines as B
from run_kdd_baselines import grid
B.FAM = {
    "de": B.FAM["de"], "de_linpace": B.FAM["de_linpace"],
    "fixed_reserve": B.FAM["fixed_reserve"], "de_reserve": B.FAM["de_reserve"], "paced_gate": B.FAM["paced_gate"],  # amendment 2: reserve comparators (fixed and dynamic) in the same run
    "pace_nopause": grid("dpace", on_boost=(1.0, 1.5, 2.0)),
    "forecast_pace": grid("dfore", win=(1000, 2000), w_long=(0.5, 1.0), h=(0.03, 0.05), b=(0.002,), on_boost=(1.0,)),
    "risk_active": grid("drisk", gamma=(0.5, 1.0, 2.0), h=(0.05,), b=(0.002,), on_boost=(1.0,)),
}
def wt(a): fam, ci, ti, reps = a; c = B.TUNE_CELLS[ti]; return [B.one(fam, ci, c["scenario"], c["delay"], 96_000_000 + 1000 * ti + rep) for rep in range(reps)]
def we(a): fam, ci, ti, reps = a; c = B.EVAL_CELLS[ti]; return [B.one(fam, ci, c["scenario"], c["delay"], 96_500_000 + 1000 * ti + rep) for rep in range(reps)]
B.work_tune, B.work_eval = wt, we
if __name__ == "__main__":
    exec(open("scripts/run_kdd_baselines.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), {**B.__dict__, "__name__": "__main__"})
