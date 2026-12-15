# Prior-art and novelty audit (2026-12-15)

Method: two web searches (snippet-level only; full papers not read) plus the manuscript's `refs.bib`. This is a **screening**, not a literature review. No novelty is established;
the table says what must be checked by the authors reading the papers before submission.

| Work | What it does | Relation to this paper | Already cited |
|---|---|---|---|
| Podkopaev & Ramdas 2022, tracking risk of a deployed model, harmful shift detection (arXiv 2110.06177) | Sequential test for risk increase via sequential estimation; labels revealed after prediction or in delayed batches | Closest monitoring framework. Our setting adds selective labels, a paired reference policy and a tariff-limited query budget | yes (`podkopaev2022tracking`) |
| Amoukou et al. (label-free harmful-shift detection, proxy for error) | Detects harm without labels | Different information regime; we use limited labels | check (not in refs.bib by name) |
| Xu, Karampatziakis, Mineiro 2024, active anytime-valid risk control (arXiv 2406.10490) | Label-query policy with expected label budget, optimal labelling policy | Closest on the "budgeted querying with inverse-propensity" side; our gating queries only on disagreement and studies the growth ratio q/r | yes (`xu2024active`) |
| Csillag et al. 2025 prediction-powered e-values (arXiv 2502.04294) | PPI inside e-value procedures | Our secondary comparator (uniform PPI) is this family | yes (`csillag2025`) |
| Kilian, Cortinovis, Caron 2025, anytime-valid PPI confidence sequences (arXiv 2505.18000) | Confidence sequences with predictions | Same family; not in refs.bib by name | check |
| arXiv 2605.28533 (2026), testing by betting under label/concept shift | Betting e-process, power gains over PPI | Possibly overlaps with the betting construction; abstract does not mention disagreement. Needs a full read | check |
| Zrnic & Candes 2024 active statistical inference | Active labelling for inference | Related budgeted-query theory | yes (`zrnic2024active`) |
| Waudby-Smith & Ramdas 2024 betting CS; Ramdas et al. 2023 SAVI | Betting and e-process foundations | We use these as tools | yes |
| Selective-labels literature (e.g., Lakkaraju et al.) and causal monitoring (Pirracchio & Xia) | Missing outcomes from deployment decisions; causal effect of deployment | Our "selective-label" claim should be scoped to a known-propensity query design, not unknown selection | partly; check |

## What this paper can defensibly claim (given evidence)
1. A closed-form growth predictor for a gated, inverse-propensity-weighted betting monitor, with a ratio about q/r to uniform sampling **under i.i.d. disagreement and a pre-fixed stake** (registered tests C3).
2. Where it breaks: strong disagreement clustering (T2 failed), high disagreement (ratio near 2.4x), real drifting data (Gas Sensor: detection not reliably better than uniform).
3. Calibration holds in all tested generators and on EIA/Gas Sensor nulls, with the caveat that several nulls are weakly informative.
4. Operating-region map and pacing trade-offs.

## What it must not claim
- First or only method for label-efficient harm monitoring; that is not established by a snippet-level search.
- Novelty of the betting e-process or of inverse-propensity weighting in itself.
- Disagreement gating as new without comparing to other query-selection rules from the active-testing literature (not implemented here; algorithm searches are out of scope for the loop).

## Actions for the authors
Read 2605.28533, 2406.10490 and Amoukou et al. in full and add missing citations (Amoukou, Kilian et al.). The "100/100 discordant wins" and any "first" language should be removed unless a source record and a full literature check support it.
