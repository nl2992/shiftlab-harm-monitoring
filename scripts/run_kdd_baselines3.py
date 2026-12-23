"""Protocol 11 amendment 4 (PID comparator). Usage: tune OUT.csv [workers] | select TUNE.csv PICKS.json | eval PICKS.json OUT.csv [workers]."""
import sys
sys.path.insert(0, "scripts")
import run_kdd_baselines as B
from run_kdd_baselines import grid
B.FAM = {
    "de": B.FAM["de"], "de_linpace": B.FAM["de_linpace"],
    "pid_pace": grid("dpid", kp=(10.0, 30.0, 100.0), ki=(0.0, 1.0), pause=(False,), h=(0.03,), b=(0.002,), on_boost=(1.0,)),
    "pid_pause": grid("dpid", kp=(10.0, 30.0, 100.0), ki=(0.0, 1.0), pause=(True,), h=(0.03,), b=(0.002,), on_boost=(1.0,)),
}
def wt(a): fam, ci, ti, reps = a; c = B.TUNE_CELLS[ti]; return [B.one(fam, ci, c["scenario"], c["delay"], 99_300_000 + 1000 * ti + rep) for rep in range(reps)]
def we(a): fam, ci, ti, reps = a; c = B.EVAL_CELLS[ti]; return [B.one(fam, ci, c["scenario"], c["delay"], 99_600_000 + 1000 * ti + rep) for rep in range(reps)]
B.work_tune, B.work_eval = wt, we
if __name__ == "__main__":
    exec(open("scripts/run_kdd_baselines.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), {**B.__dict__, "__name__": "__main__"})
