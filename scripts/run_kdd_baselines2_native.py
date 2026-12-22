"""Protocol 11 amendment 3: secondary native-engine comparison. DE-derived arms run on their native fast e-process (mix); HPP, calendar reserve and paced gating on SR
(as in the paper's other tables). Same cells, seeds and procedure as run_kdd_baselines2.py; tuning and selection are repeated on the native engines.
Usage: tune OUT.csv [workers] | select TUNE.csv PICKS.json | eval PICKS.json OUT.csv [workers]."""
import json, sys
sys.path.insert(0, "scripts")
import run_kdd_baselines2 as R2  # sets B.FAM and the seed blocks
import run_kdd_baselines as B
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
from run_kdd_validation import build
ENG = {"de": "mix", "de_reserve": "mix", "pace_nopause": "mix", "forecast_pace": "mix", "risk_active": "mix", "de_linpace": "sr", "fixed_reserve": "sr", "paced_gate": "sr"}
def one(fam, ci, scenario, delay, seed, harm="strong", onset=0.5, budget=0.10, family="A"):
    kind, kw = B.FAM[fam][ci]; st = make_stream(StreamSpec(scenario, family=family, harm=harm, onset_frac=onset), seed); on = st.onset
    r = run_monitor(st, build((kind, kw)), budget, engine=ENG[fam], delay=delay, drain=True); al = r.alarm
    return dict(family=fam, cfg=ci, params=json.dumps(kw), scenario=scenario, delay=delay, detected=int(al is not None and on is not None and al >= on),
                pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9))
B.one = one
if __name__ == "__main__":
    exec(open("scripts/run_kdd_baselines.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), {**B.__dict__, "__name__": "__main__"})
