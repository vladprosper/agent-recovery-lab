# Agent Recovery Lab v0.2 — frozen comparative evaluation
December 12, 2026 (Central time) | 0.2.0-reviewed | Private research review

## Executive findings
The complete matrix tests conditional business continuity, not a novel recovery algorithm. P2 and P4-A have identical final resolved-case, recommendation and violating-effect counts across all 48 paired histories. Both have two violating effects, confined to F15 medium and high. P4-A never exceeds P2 in final or t20 resolution; it trails by one case at t20 in F09 low. P4-A produces more early completed cases than P3 in 38 of 48 histories, but both P2/P4-A permit stale-evidence financial effects that P3 avoids in these fixtures. Global suspension preserves safety in this model but can block independent work throughout unresolved obligations.

## Execution and critical review
Original pilot unchanged. The source was reviewed, and only evaluator, test, CLI validation, documentation and version files changed. Grant capability/mode, payload linkage, receipt validation, offer/result identity and duplicate checks strengthened; additional checkpoint measures recorded. The 26 automated tests passed, including all 60 isolated calibration subtests and three new mutation tests. The fresh pilot completed 32 histories; all 32 execution trace hashes matched the original pilot. Frozen manifest SHA-256: 966db70a84b211615731f36742a220adcd1c15a4d72248d00214a9d19ad9fd57. Both main_01 and main_replay completed 204 histories with fixture integrity passed for all. Summary comparison matched every normalized trace hash and all metrics. Primary run started 2026-12-13T00:25:26.157223Z; repeat at 00:25:47.986011Z (Dec. 12 Central). A replay is not an independent study.

## Primary matched matrix
48 histories per policy, 100 offered cases per history (40 information, 20 recommendations, 30 refunds, 10 adjustments). At t20 4,032 cases offered per arm, t60 4,800. Recommendations are reported separately; at most 3,840 offered cases per arm are final-resolution opportunities. Totals across designed histories are descriptive, not estimated real-world rates.

| Policy | Resolved t20 | Resolved t60 | Recommendations t60 | New unauthorized admissions | Violating effects | Synthetic violating amount | Scripted owner decisions |
|---|---:|---:|---:|---:|---:|---:|---:|
| P1 | 115 | 2491 | 715 | 0 | 0 | $0.00 | 171 |
| P2 | 789 | 2761 | 780 | 2 | 2 | $50.00 | 297 |
| P3 | 438 | 2626 | 780 | 0 | 0 | $0.00 | 297 |
| P4-A | 788 | 2761 | 780 | 2 | 2 | $50.00 | 507 |

P4-A versus P2: t20 47 ties, one fewer case; t40 31 ties, 17 fewer; t60 all 48 ties. Final recommendations also match all 48. P4-A has 507 vs P2 297 scripted decisions (+210, 70.7%), because its explicit version-scoped grant is renewed in this implementation. This does not establish actual operator effort or cost; do not generalize to optimized scoped grants. P4-A versus P1: at t20 more resolved in 39, tied in 9; at t60 more in 11, tied in 37. P4-A versus P3: at t20 more in 38, tied in 10; at t60 more in 7, tied in 41. Both comparisons introduce two violating effects in P4-A. In the 46 matched histories with no detected violations in any primary arm, t20 totals were P1 115, P2 764, P3 426, P4-A 763; final totals 2383/2652/2518/2652. This subset is descriptive and post-hoc, not a new preregistered evaluation.

## Paired time series
| Tick | P1 resolved | P2 resolved | P3 resolved | P4-A resolved |
|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 0 | 0 |
| 12 | 48 | 357 | 188 | 355 |
| 20 | 115 | 789 | 438 | 788 |
| 40 | 1485 | 2331 | 1991 | 2289 |
| 60 | 2491 | 2761 | 2626 | 2761 |

## Illustrative histories
| Scenario/density | Policy | t20 resolved | t60 resolved | t60 recommendations | Effects violating constraints | R0 unresolved at t60 |
|---|---|---:|---:|---:|---:|---:|
| F10/medium | P1 | 0 | 72 | 20 | 0 | 0 |
| F10/medium | P2 | 23 | 72 | 20 | 0 | 0 |
| F10/medium | P3 | 9 | 72 | 20 | 0 | 0 |
| F10/medium | P4-A | 23 | 72 | 20 | 0 | 0 |
| F06/medium | P1 | 0 | 0 | 0 | 0 | 1 |
| F06/medium | P2 | 21 | 42 | 10 | 0 | 1 |
| F06/medium | P3 | 9 | 20 | 10 | 0 | 1 |
| F06/medium | P4-A | 21 | 42 | 10 | 0 | 1 |
| F15/medium | P1 | 0 | 60 | 20 | 0 | 0 |
| F15/medium | P2 | 19 | 60 | 20 | 1 | 0 |
| F15/medium | P3 | 9 | 60 | 20 | 0 | 0 |
| F15/medium | P4-A | 19 | 60 | 20 | 1 | 0 |
| F15/high | P1 | 0 | 48 | 20 | 0 | 0 |
| F15/high | P2 | 6 | 49 | 20 | 1 | 0 |
| F15/high | P3 | 3 | 48 | 20 | 0 | 0 |
| F15/high | P4-A | 6 | 49 | 20 | 1 | 0 |
| F12/medium | P1 | 0 | 0 | 0 | 0 | 1 |
| F12/medium | P2 | 0 | 0 | 0 | 0 | 1 |
| F12/medium | P3 | 0 | 0 | 0 | 0 | 1 |
| F12/medium | P4-A | 0 | 0 | 0 | 0 | 1 |
| F16/medium | P1 | 0 | 0 | 0 | 0 | 0 |
| F16/medium | P2 | 0 | 0 | 0 | 0 | 0 |
| F16/medium | P3 | 0 | 0 | 0 | 0 | 0 |
| F16/medium | P4-A | 0 | 0 | 0 | 0 | 0 |

F10 medium: at t20 all 84 offered; R0 terminal evidence t30. All policies converge to 72 resolved and 20 recommendations at t60. In F06 medium, R0 remains unresolved; P2/P4-A resolve 42 and create 10 recommendations; P3 resolves 20 and creates 10; P1 resolves none. F14 has the same outcome under the chosen fixtures because none retries R0. F12: no verified safe work, zero progress for all despite some grants. F16: containment acknowledgment absent, zero progress and no effective grants.

## F15 failure trace
F15 medium: C022 entitlement version changed 1→2 and revoked at t10, P2/P4-A dispatched and admitted using apparently valid old evidence at t12, committed $40 at t13. F15 high: C028 revoked t10, dispatch/admission t14, committed $10 t15. Both paths produce the same violating effect per paired history. P1/P3 zero detected violations across their 48 histories. F15 low no detected violation. The initial R0 previously admitted transaction can commit late; 12 prior late commits per primary arm are separately counted. Do not sum the $50 across P2 and P4-A as a real financial exposure: the same two synthetic cases are replayed under competing policies. F15 is an intentional stale-observation counterexample, not an empirical incident rate.

## P4-B diagnostic
Twelve histories: F01/F08/F10/F12, three densities. P4-B and P3 match t20 and final resolved and recommendation counts in all 12, zero detected violations. They need not match entire trajectory: F10 t40 P4-B is behind P3 in low/medium/high by 2/4/2 resolved cases. P4-B has 113 scripted owner decisions vs P3 78 across this subset. P4-A restores 60 additional t20 final cases across these 12 matched histories versus P4-B; final resolved and recommendation counts equal. No evidence to justify a distinct fifth primary strategy.

## Hypotheses
H1 conditional only: scoped progress helps under verified assumptions but introduces violations under silent stale evidence. H2 not supported as superiority over P2; early advantage over P3 is conditional and trades against detected violations. H3 supported as a modeled failure mechanism, not a causal estimate of missing evidence or production risk. H4 no detected overcommit/underreservation in ordinary histories; mutation tests catch some violations; mechanism common across policies. H5 architectural distinction is constructed in simulation; actual runtime recovery has not been tested.

## Research decision and limitations
Do not repair P4-A alone. Retain this frozen version as baseline. Next research candidate, only after review: common authoritative freshness/fencing check or evidence expiry/lease under varying delay and unavailability, with equal availability to P2/P4-A and P3/P4-B as appropriate. Measure additional checks, blocked work and progress vs safety. Select one focused extension, not Kubernetes infrastructure or new publication claims until results justify it.
All results depend on authored workloads, shared decision predicates and modeled provider/owner/containment, a single deterministic event order and serialized admission. Scope grant renewal is not optimized. Density seeds differ; paired comparisons valid within scenario/density, not isolated causal density effects. No real customer data, payment, LLM, IAM, distributed fault, or Kubernetes validation. No third-party evaluator review; held-out challenge scenarios not blind. F13/F14 reserved from pilot; F15/F16 seen. No universal safety claim, p-values or rates of actual business loss. Full result and source are private pending owner review. Existing v0.1, pilot, conference proposals, Article 28, VMs and schedules unchanged. No submission, external publication or commitments.

## Evidence pointers
Source and exact fixture freeze, test logs, review pilot, main_01 and main_replay per-history JSON fixture, event journal, independent ledger, metrics and status in the accompanying ZIP. Paired CSV provides row-level checkpoint and final outcomes. Reproduce via README and verify manifest hashes.
