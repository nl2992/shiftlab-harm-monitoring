# Paper 3 idea evaluation (HKUSTDial `idea-evaluator`, run 2026-12-13 before any Paper 3 code)

Idea evaluated: Reserve-Aware Evidence Allocation (RAEA): reserve a fraction of a hard
label-dollar budget, release it on a time schedule or early on evidence, choose the query rate
from a grid by predicted log-growth minus a dual budget price, and enforce the cap with a
predictable guard.

## 1. First impression

- Paper type: New Setting with a Novel Method candidate. The setting is paired, gated
  decision-harm monitoring under a pathwise dollar cap with time-varying disagreement and
  tariffs. The method is a reserve-and-release allocation rule.
- One-sentence story: a monitor with a hard label budget must not spend it all on a harmless
  disagreement burst, nor dilute every label by pacing; holding back a reserve that is released
  by time or evidence may detect late harm that both incumbents miss.

## 2. Fatal-flaws audit

| # | Flaw | Severity | Defense |
|---|---|---|---|
| F1 | Novelty against observation-control change detection and active anytime-valid labelling. Retrieved closest work: Banerjee & Veeravalli, *Data-Efficient Quickest Change Detection in Minimax Settings* (arXiv 1211.3729; on-off observation control with a pre-change observation-fraction constraint); Fellouris & Veeravalli, *Quickest Change Detection with Controlled Sensing* (IEEE JSAIT 2024, arXiv 2310.17223; Windowed Chernoff-CuSum); Xu, Karampatziakis & Mineiro, *Active, anytime-valid risk controlling prediction sets* (NeurIPS 2024, arXiv 2406.10490; label policies under an expected budget); Li et al., *Active Sequential Two-Sample Testing* (arXiv 2301.12616; hard label budget, retain on exhaustion); Liu, Jiang & Li, *Non-stationary Bandits with Knapsacks* (NeurIPS 2022, arXiv 2205.12427; primal-dual allocation under drifting consumption). Differing axes: none of these imposes a **pathwise** dollar cap with **time-varying tariffs** on a **gated paired-cost** e-process whose **support bound depends on the query rate**. DE-CuSum constrains the fraction of observations, not an almost-sure spend, and assumes a known post-change law. | MAJOR | Claim only the narrow setting. Run DE-CuSum-style on-off control (skip while evidence is low) as a named arm, so that a reviewer cannot say the reserve is DE-CuSum in disguise. |
| F2 | Close relative already failed in this programme: the data-efficient e-detector (ledger M4, sampling intensity follows evidence) detected 55% against 100% at its primary cell. RAEA's evidence-triggered early release is the same mechanism family. Not data-refuted for the reserve itself, which is untested. | MAJOR | Ablate: reserve with time-only release versus reserve with evidence release. If only the evidence part carries the gain, treat it as the M4 failure resurfacing and report it as such. |

No CRITICAL flaw: the reserve mechanism is untested, not refuted.

## 3. Lifecycle and capability

| Aspect | Input | Assessment |
|---|---|---|
| Idea category | Foundational theory plus application | Theory part (T3) is the long pole |
| Lifecycle | 6-12 months for a sequential-allocation niche | Field moves slowly; low scoop risk for the narrow setting |
| Effort | One researcher, existing codebase, ample CPU | Simulation and replay fit on CPU; GPU not needed |
| Fit | | Green for WP0-WP5; Yellow for T3 |

## 4. Five-dimension radar

| Dimension | Score | Evidence | Lift |
|---|---|---|---|
| Higher | 5 | No grounds yet: no detection result for the reserve exists | WP4 grid on the late-onset burst cell |
| Faster | 5 | No grounds given | Restricted mean delay |
| Stronger | 7 (mechanism-based, not yet confirmed by data) | Repository data show both failure modes: fixed exhausts at 2% on EIA, paced dilutes under bursts. A reserve targets exactly the exhaustion side while keeping `q` (and hence the bound) high | Emphasise robustness to benign bursts |
| Cheaper | 6 (mechanism-based) | Equal detection at lower spend is a stated success route | Report dollars spent at matched detection |
| Broader | 4 | Single monitor family | Second generator |

## 5. Paradigm-shift probe

| Probe | Answer | Rationale |
|---|---|---|
| First principles | No | Allocation under a budget is classical |
| Elephant in the room | Yes | Budgeted monitors are usually evaluated at expected, not pathwise, spend |
| Technology cycle | No | |
| Hamming | No | A solved version would help practitioners, not change the field |

Disruptive potential: none.

## 6. Feasibility

| Risk | Level | Mitigation |
|---|---|---|
| Compute | Low | Vectorise replay across streams on CPU |
| Data | Medium | EIA prospective window needs post-freeze data with provenance; fall back to stating it as unavailable |
| Engineering | Low | Reuse pacer, e-processes, policies |
| Timeline | Medium | T3 regret bound may not close; do not promise a rate |

## 7. Verdict

**Accept with Revisions** — worth pursuing, pending the validation experiment.

Top three actions:
1. WP1: show on S3 (benign burst, late harm) that fixed and paced both leave a measurable gap to
   an oracle allocation. Without that gap there is nothing to allocate.
2. Add a DE-CuSum-style on-off arm and a reserve-only ablation, so the contribution is
   attributable to the reserve and not to evidence-driven sampling (M4).
3. Restrict the claim to the pathwise-dollar, tariff-varying, q-dependent-bound setting.
