# Loop prompt for tracker 5

Read `docs/KDD_TRACKER5.md` (rules + items), the last 10 lines of its Log, `git status`, and `ps aux | grep run_kdd` first.

One tick:
1. If a background job I started is still running, do nothing except (if finished) analyse it; otherwise stay idle and exit the tick.
2. Pick the first item in `docs/KDD_TRACKER5.md` that is unchecked, not `[!]`, and whose dependencies (see Dependency order) are met. Do ONLY that item, or one coherent step of it.
3. Follow the Rules section exactly: freeze and commit the protocol before any run, fresh seeds from 98,000,000, no gate changes, 0 violations. Long runs via run_in_background; the next tick analyses them.
4. Verify (tests for code changes: `.venv/bin/python -m pytest -q -x` on touched areas; recompute any number you write from archives).
5. Update the tracker item (tick with evidence, or add sub-progress), append a Log line, commit with a clear message (never `main.bbl`, never raw `artifacts/dev` scratch unless the item says to archive). End the message with the attribution line the harness requires.
6. Stop and ask the user (do not proceed) when: a push or merge is needed (dataset downloads are pre-approved: never ask, follow the provenance rules in the tracker), a frozen gate would have to change, or two consecutive ticks failed on the same item (mark it `[!]` with the reason).
7. When every item is checked or `[!]`, delete the loop (CronDelete) and report a summary.
Do not spawn subagents unless the item needs wide reading; keep each tick to one item.

Writing rule (user, 2026-12-22): negative results are never a key point of argument or a contribution. Abstract, introduction, contribution list and section openers lead with supported positive claims; failures and exclusions appear only as neutral scope statements in limitations or the appendix.
