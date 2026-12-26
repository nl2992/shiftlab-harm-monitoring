# Protocol 35 scope (draft, not frozen): end-to-end correctness of the production monitor

Origin: Codex ARIS round (2026-12-26), weakness W1. The validity proof (appendix, "Proof sketches") is written for the mathematical process: factor V_t = -eps on active events without a purchase, V_t = -eps + C_t/q_t on purchases, factor 1 when q_t = 0, factors applied in event order or in reveal order. The production monitor (`run_monitor` in `src/shiftlab/kdd/monitor.py`) is a 200-line imperative loop with a heap for delayed releases, a clip of |V| to the bound, a q = 0 branch, a drain branch after exhaustion, and two delay code paths (scalar `delay`, array `delays`). Nothing in the paper shows that the code computes the process the proof covers. Nothing here is run or frozen.

## Question
Does `run_monitor`, with each reported policy, compute exactly the e-process defined in the paper, and is that e-process a supermartingale under the null in event order and in reveal order, on every stream small enough to enumerate?

## Design
**Layer 1 (e-process and release layer; enumeration).** An independent reference implementation written from the paper's definitions only (it imports no monitor code): it takes the stream arrays, the policy's rate trace q_t, delays, and builds the engine value as the direct product over released factors, ordered by reveal clock with ties by event order (or by event order for prefix release). Streams: n in {6, 8, 10}; disagreement, label cost and coin enumerated over a finite grid (disagreement in {0,1}, cost in {0, c}, coin in a 3-point grid straddling q_t); delay vectors with entries in {0,1,2,3}, constant and random. Engine: SR mixture with a small spacing and alpha = 0.5 so that alarms occur. Compared per stream: alarm time, stop time, spend, n_requested, n_released, n_pending, and the log e-value trace (tolerance 1e-9). Policies: fixed gate, DE-CuSum-style pausing, HPP, fixed reserve, HPP with pending-aware variant. Includes streams where q_t = 0 (pause), where the hard cap binds, and with `drain` on and off.

**Layer 2 (null expectation by exhaustive enumeration).** For the same grid, the exact null expectation of the final e-value (law of disagreement and labels fixed to a null with C_t having conditional mean eps) is computed by full path enumeration for event order and reveal order. Gate: E0[e] <= 1 + 1e-9 for every policy and delay configuration. Negative control (expected to exceed 1, shows the check has power): outcome-dependent delay, and the label-leak case of the paper's counterexample. Reported either way.

**Layer 3 (policy layer; random streams).** A reference re-implementation of the HPP rate (pacing, clip, floor, on-off statistic S, timed recovery) and DE-CuSum-style pausing written from the algorithm box, compared with the production policies on 20,000 random streams per arm (n = 400 to 2400, delays 0, 25, 100 constant and geometric). Gate: identical q trace to 1e-12 and identical alarm and spend.

**Layer 4 (delay paths).** Scalar `delay=d` against array `delays=[d]*n` and `order="prefix"` against `order="reveal"` for constant arrays, on the Layer 3 streams. The paper reports that scalar and array zero delay differ in alarms on 12% of zero-delay streams for pausing policies. Layer 4 identifies which path matches the reference, the mechanism of any difference, and whether any reported cell used the other path.

## Proposed hypotheses (to be frozen)
- **H-C1:** Layer 1 agrees with production on all enumerated streams (alarm, stop, spend, counts exactly; log e-values within 1e-9), for every policy.
- **H-C2:** Layer 2 exact null expectation <= 1 + 1e-9 in every configuration that satisfies (FH), (ND), (LCI); the negative controls exceed 1.
- **H-C3:** Layer 3 agrees on all random streams (q trace within 1e-12, identical alarm and spend).
- **H-C4:** Layer 4: for d >= 1 scalar and constant-array paths give identical results on all streams; the zero-delay difference is explained and every reported protocol is classified by path.

## Decision rule
All met: the appendix gains one sentence stating the check (number of enumerated streams, exact null expectation, agreement) and the proof sketch is linked to it; the delay-path caveat is replaced by its explanation. A mismatch in Layer 1 or 3 that is a code defect: logged as an amendment before any reported run, fixed, every affected headline cell rerun on fresh seed blocks under the earlier frozen gates, and the paper's numbers replaced by the rerun numbers with a neutral note. A mismatch that is a paper-definition defect: the paper text is corrected, no rerun. A Layer 2 failure in a configuration the proof covers: the proof statement is narrowed to the verified conditions. Gates are not moved after results.

## Risks
Enumeration covers small n only; larger n is covered by Layer 3 and by the existing unit tests. The reference shares the author's reading of the definitions, so Layer 1 checks the code against the paper, not the paper against the literature; the Layer 2 enumeration is the independent check of the martingale property.

## Decisions needed before freezing
None blocking: defaults above stand (n up to 10, five policies, 20,000 random streams per arm).
