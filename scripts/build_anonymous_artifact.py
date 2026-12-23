"""P3.4: build an anonymised reproduction artifact. Usage: OUT_DIR. Renames the package (shiftlab.kdd -> hppkit), drops author, repository and sibling-project references, copies code, tests, protocols, results and raw archives."""
import glob, os, re, shutil, sys
out = sys.argv[1]; assert not os.path.exists(out), "output directory must not exist"; os.makedirs(out)
SKIP_DOCS = re.compile(r"KDD_TRACKER|KDD_LOOP_PROMPT|KDD_TODO|overlap_audit|PRIOR_ART|priorart")
BAD = re.compile(r"shiftlab-[a-z\-]+|harm-budget|label-cost|rbdp|failure-atlas|nigel|lucas|gmail|/Users/|aris-src|IJCAI|TMLR", re.I)
def cp(src, dst, text=False):
    os.makedirs(os.path.dirname(os.path.join(out, dst)) or out, exist_ok=True)
    if text:
        s = open(src, errors="ignore").read().replace("shiftlab.kdd", "hppkit").replace("shiftlab/kdd", "hppkit").replace("shiftlab", "hppkit")
        open(os.path.join(out, dst), "w").write(s)
    else: shutil.copy(src, os.path.join(out, dst))
cp("src/shiftlab/dive/eprocess.py", "src/hppkit/dive/eprocess.py", True); open(os.path.join(out, "src/hppkit/dive/__init__.py"), "w").write("")
for f in glob.glob("src/shiftlab/kdd/*.py"): cp(f, "src/hppkit/" + os.path.basename(f), True)
for pat in ("scripts/*kdd*.py", "scripts/*criteo*.py", "scripts/build_openml_p15.py", "scripts/build_p21_benign.py", "scripts/build_p23_gas.py", "scripts/build_openml_streams.py", "scripts/build_gas_sensor.py", "scripts/prep_criteo.py", "scripts/make_confirm_figure.py"):
    for f in glob.glob(pat):
        if "anonymous_artifact" not in f: cp(f, f, True)
cp("tests/test_kdd_monitor.py", "tests/test_kdd_monitor.py", True)
skipped = []
for f in glob.glob("docs/*"):
    if os.path.isdir(f) or SKIP_DOCS.search(os.path.basename(f)) or not re.search(r"kdd|external_datasets", os.path.basename(f), re.I): continue
    if f.endswith((".md", ".txt", ".json", ".csv")):
        s = open(f, errors="ignore").read()
        if BAD.search(s):
            s2 = BAD.sub("[omitted]", s); os.makedirs(os.path.join(out, "docs"), exist_ok=True); open(os.path.join(out, f), "w").write(s2.replace("shiftlab", "hppkit")); skipped.append(f)
        else: cp(f, f, True)
for f in glob.glob("artifacts/kdd_raw/*"): cp(f, f)
for f in ("papers/kdd2027/main.tex", "papers/kdd2027/refs.bib") + tuple(glob.glob("papers/kdd2027/fig_*.pdf")): cp(f, f)
open(os.path.join(out, "pyproject.toml"), "w").write('[build-system]\nrequires = ["setuptools>=68", "wheel"]\nbuild-backend = "setuptools.build_meta"\n\n[project]\nname = "hppkit"\nversion = "0.1.0"\nrequires-python = ">=3.11"\ndependencies = ["numpy>=1.24", "scipy>=1.10", "pandas>=2.0", "scikit-learn>=1.3", "matplotlib>=3.7", "pyarrow>=18", "requests>=2.32"]\n\n[tool.setuptools.packages.find]\nwhere = ["src"]\n\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = [".", "src", "scripts"]\n')
open(os.path.join(out, "README.md"), "w").write("""# Reproduction artifact (anonymised)

Code, frozen protocols, results and raw archives for the submission *Preserving Audit Capacity for Sequential Model Regression Detection under Delayed Feedback*.

- `src/hppkit/`: the monitor (policies including horizon-paced pausing `DELinearPace`, DE-CuSum-style pausing, calendar reserve, PID pacer), the stream generators and the delay models.
- `scripts/`: one runner and one analysis script per protocol; `audit_kdd_paper_numbers.py` recomputes the manuscript's headline numbers from the archives.
- `docs/`: each protocol (committed before its run), its results and raw analysis output.
- `artifacts/kdd_raw/`: gzip CSV archives of every reported run.
- `papers/kdd2027/`: manuscript source and figures.

Setup: `pip install -e .` (Python 3.11+). Tests: `pytest -q`. Audit: `PYTHONPATH=src:scripts python scripts/audit_kdd_paper_numbers.py` (reads the archives; 0 failures expected). Re-running a protocol: `PYTHONPATH=src:scripts python scripts/run_kdd_<name>.py OUT.csv 8` with the seeds in its protocol file. External datasets (OpenML, Gas Sensor, UNSW-NB15, EIA, Criteo attribution) are public; URLs, sizes and SHA-256 are in `docs/external_datasets_provenance.md`; place downloads under `data/`.
""")
print("built", out, "files", sum(len(f) for _, _, f in os.walk(out)), "docs rewritten:", len(skipped))
