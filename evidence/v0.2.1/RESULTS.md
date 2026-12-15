# Agent Recovery Lab v0.2.1 — Recovery economics and evidence verification
December 12, 2026 (Central) | Private research extension | Review before external use

## Findings
1. Source-version fencing eliminated the two stale-entitlement financial effects per arm in the modeled matrix without changing legitimate completion counts at ticks 20 and 60 in any of the 48 paired histories for either P2 or P4-A when immediately available.
2. Shortening effective grants from 10 to 2 ticks did not eliminate either effect. Both arms issued 1,233 scripted owner decisions instead of 297 (P2) or 507 (P4-A). Cached evidence can be repeatedly reauthorized without being current.
3. Verification availability has a material business-continuity effect: a minimum two-tick delay and an outage t7–29 reduced progress. Final totals can hide substantial accumulated delay.
4. P4-A still has no demonstrated advantage over strong conventional recovery. Under these modeled configurations, P2 has equal or very similar progress and fewer authorization decisions; the experimental grant-renewal mechanism is not an optimized implementation or measured labor cost.
5. Economics is a sensitivity layer, not a substitute for authorization or safety. Cost estimates depend on declared hypothetical weights; no production losses, labor or service timing measured.

## Method and execution
Frozen v0.2 fixture manifest SHA-256 966db70a84b211615731f36742a220adcd1c15a4d72248d00214a9d19ad9fd57; baseline ZIP SHA-256 928065b993e7d61afe391f99574f8b000a1f2f282054baaa1efa592d4b3ce9f2. Source unchanged. 16 fault families × 3 synthetic workload variants × 2 policies × 5 verification modes = 480 completed histories (96 exact cached-baseline reproductions, 384 modified). A prior exploratory 50-history pilot precedes minor verification/scoring corrections. Final 31 automated tests passed; 50 exact final-source repeats across hash seeds, not a full-matrix repeat. Additional audit linked all 7,142 ordinary new financial admissions in 288 fenced histories to a source match at the admission tick. First full run hit a tool time limit at 352 completed, one incomplete; 128 remaining completed separately. No deletion or change to original baseline. Raw logs and manifest retained. No blinded or independent human review. P1/P3 economics uses 96 original histories; no new verification runs for these controls.

Modes: cached; shorter grant (2-tick effective lifetime, renewed against existing cache); immediate financial source compare; minimum 2-tick delayed compare; source unavailable at t7–29 with 5-tick backoff following failed check. Verification applied equally to P2 and P4-A and only to newly admitted financial actions after ordinary policy eligibility. It compares source approval and entitlement values/versions at the simulated admission instant; no source state injected into the policy cache and no new authorization from a check. No actual race, network, MCP, LLM, IAM, external payment or Kubernetes validation. Serialized source fence assumes an atomic comparison/admission boundary. It does not verify every possible dependency or solve external transactions already in flight. Original prior R0 late effects (12 per primary arm) remain separate; 9 original obligations remain unresolved per arm at horizon. No repeat of the original uncertain refund. The repeated mismatches are verification attempts, not new distinct unauthorized effects.

## Observed results (48 matched histories per row; 4,032 cases offered at tick 20 and 4,800 by tick 60)
| Policy | Verification | Resolved t20 | Resolved t60 | Recommendations t60 | Unauthorized effects | Scripted decisions | Source requests | Unfinished case-ticks |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| P2 | Cached | 789 | 2761 | 780 | 2 | 297 | 0 | 118406 |
| P2 | Short grant | 789 | 2761 | 780 | 2 | 1233 | 0 | 118403 |
| P2 | Immediate | 789 | 2761 | 780 | 0 | 297 | 1205 | 118451 |
| P2 | Delayed | 538 | 2687 | 760 | 0 | 297 | 1193 | 142423 |
| P2 | Outage | 196 | 2759 | 779 | 0 | 297 | 2421 | 158477 |
| P4-A | Cached | 788 | 2761 | 780 | 2 | 507 | 0 | 119945 |
| P4-A | Short grant | 788 | 2761 | 780 | 2 | 1233 | 0 | 119945 |
| P4-A | Immediate | 788 | 2761 | 780 | 0 | 507 | 1205 | 120007 |
| P4-A | Delayed | 536 | 2680 | 758 | 0 | 507 | 1190 | 144317 |
| P4-A | Outage | 197 | 2758 | 778 | 0 | 507 | 2396 | 159318 |

P2 outage has 1,219 unavailable requests, and P4-A 1,194. At tick 20 delay reduces P2 legitimate resolutions by 251 (31.8% relative to cached); outage reduces them by 593 (75.2%). At tick 60 outage trails only two. Compared to immediate fencing, outage has 40,026 additional unfinished case-ticks for P2; delay 23,972. P4-A analogous differences 39,311 and 24,310. Delay and outage variants preserve zero detected violations in these histories, not proof of general safety. The shared finite evaluation capacity, backoff and serialized timeline affect these measurements.

## Economic calculation
For each history, conditional modeled cost = unrecovered violating amount + remediation labor + oversight labor + weighted unfinished case-ticks + source-check cost. Use ordinary unauthorized effects (two effects totaling $50 in each cached/short-grant arm) not old authorized late effects. Exposure/reserved money reported separately, not assumed lost. A scripted decision may not require human involvement; apply a hypothetical fraction. Remediation and oversight are disjoint assumed activities; no separate labor cost for normal transactions or automated policy decisions. Backlog is an area under the unresolved offered-work curve: count one per interval t=0..59 after arrival until durable valid result, by action. Invalid outcomes retrospectively excluded from closure; rejected/ineligible cases remain in backlog. Not every backlog tick represents avoidable loss. A recommendation is durable intermediate progress, not final case resolution. Do not treat tick duration as observed time. Cost inputs are illustrative, not calibrated benchmarks.

Illustrative inputs: 80% funds recoverable; 20 minutes remediation per violating effect; $90/hour loaded labor; 25% of scripted decisions require 3 human minutes; 1 simulated tick assumed 1 minute; waiting costs per case-hour $6 information, $3 recommendation, $12 refund, $9 adjustment; $0.01 per source request. No actual regulatory, reputational, customer-retention, SLA penalty or capital-cost model. Input scenarios in assumptions.json also vary recovery rates, human time/fraction, tick conversion, delay rates and request cost; they are not probability-weighted forecasts or confidence intervals.

| P2 mode | Unrecovered | Remediation | Oversight | Backlog | Checks | Total modeled |
|---|---:|---:|---:|---:|---:|---:|
| Cached | 10 | 60 | 334.125 | 15278.85 | 0 | 15682.975 |
| Short grant | 10 | 60 | 1387.125 | 15278.55 | 0 | 16735.675 |
| Immediate | 0 | 0 | 334.125 | 15282.85 | 12.05 | 15629.025 |
| Delayed | 0 | 0 | 334.125 | 18310.95 | 11.93 | 18657.005 |
| Outage | 0 | 0 | 334.125 | 20535.80 | 24.21 | 20894.135 |

Immediate fencing versus cached, P2: $70 modeled avoided financial/remediation cost, $4 additional backlog, $12.05 checks, $53.95 net modeled saving. Break-even source check price = ($70 − $4)/1205 = about $0.0548. P4-A: $52 net saving, break-even $0.0532. With the illustrative assumptions, delayed P2 costs $3,027.98 more than immediate and outage $5,265.11 more than immediate (both zero detected unauthorized effects). Comparing safe strategies gives a cleaner economic trade-off than treating unsafe execution as acceptable when cheaper.

| Sensitivity scenario | P2 immediate savings vs cached | P2 break-even per check | P4-A immediate savings | P4-A break-even per check |
|---|---:|---:|---:|---:|
| Low assumed costs | $13.55 | $0.0122 | $13.39 | $0.0121 |
| Illustrative | $53.95 | $0.0548 | $52.00 | $0.0532 |
| High assumed costs | $195.50 | $0.2622 | $183.80 | $0.2525 |

These break-even values only apply to the tested mix, counts and weights. A safety-required control is not optional merely because modeled expense exceeds an assumed expected loss. Full by-history data and parameterized code accompany the package. No new conference claim without owner review. Preserve v0.2, Article 28, existing proposals, VMs, schedules and holds. No submission, publication, actual infrastructure or public repository action.
