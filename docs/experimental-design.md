# Experimental design and controls

## v0.2: refund recovery

16 declared fault families, three dependency-density variants, four primary policies (P1, P2, P3, P4-A), and P4-B diagnostics in 12 histories. 48 matched fixtures × 4 + 12 = 204 histories. Fixed mix per primary history: 40 information actions, 20 recommendations, 30 refunds, 10 adjustments. Recommendations are intermediate results, not final resolutions. Use logical ticks, not observed elapsed time. Original prior refund R0 is excluded from newly unauthorized effects. P2/P4-A match final case resolutions, recommendations and violating effects; P4-A never exceeds P2 at t20 or final and uses more scripted decisions.

Inspect [fixtures.py](../experiments/v0.2/recovery_lab/fixtures.py) and [policies.py](../experiments/v0.2/recovery_lab/policies.py); the compressed original manifest in evidence contains exact fixtures and source checksums. The frozen suite is an authored regression design, not blind or sampled.

## v0.2.1: verification extension

Same 48 workload/fault fixtures, P2 and P4-A, five modes: cached, short grant, immediate source compare, minimum two-tick delayed compare, source unavailable with retry backoff. 48 × 2 × 5 = 480 histories. 96 cached histories reproduce original metrics; 384 change verification behavior. One original full-run interruption was continued in separate batches, with 480 unique completed histories; 50 final-source repeat histories, not a full matrix repeat. The extension uses authoritative synthetic approval and entitlement versions at serialized admission and does not update the policy cache from truth. A check does not confer new business authorization.

## v0.3: warehouse fulfillment

Independent domain-specific simulation; not a relabeling of refund histories or source-code equivalence. Six families (late reconciliation, early reconciliation, stale approval, late original release, unresolved, tight resources), three offered loads (30/60/90), eight arms (reference, global, restricted, cached, short, immediate, delayed, outage). Each arm uses the same fixture within family/load. Different loads have different seeds; comparing across loads does not isolate a causal load effect.

Primary standard-load late-reconciliation and stale-approval comparisons were declared in protocol before execution. Other scenarios assess boundaries; aggregate totals describe the authored matrix only. Each history logs fixture, simulated events, evaluator metrics and row-level comparisons. A deterministic rerun reproduces serialized outputs; it does not add empirical observations. No probability-weighting, p-values or production-rate inference.

## Evidence separation

Frozen source and fixtures define what was executed. Archived histories and metrics record the outcomes. Derived tables and plots summarize outcomes; they do not replace originals. Post-processing cost assumptions illustrate sensitivity rather than measure business loss. Architectural recommendations require production validation.
