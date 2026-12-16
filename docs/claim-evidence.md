# Claim-to-evidence register

Each number should cite a specific experiment, comparison and frozen artifact rather than the repository root. Stable IDs below support the working paper. Claim scope is conditional.

| ID | Supported claim | Evidence | Qualification |
| --- | --- | --- | --- |
| C01 | P4-A did not outperform P2; all 48 final resolved/recommendation/violating-effect counts tied. | [v0.2 report](../evidence/v0.2/RESULTS.md), [comparison](../evidence/v0.2/comparison.csv) | Strong conventional policy; scripted decisions not actual effort. |
| C02 | v0.2.1 immediate source comparison eliminated same two stale financial effects per matched arm without changing t20/t60 legitimate counts. | [v0.2.1 report](../evidence/v0.2.1/RESULTS.md), [derived comparison](../evidence/v0.2.1/derived-comparison.csv) | Serialized synthetic admission; counterfactual effects not additive. |
| C03 | Shorter grants did not prevent stale effects; 1,233 scripted decisions in each short arm vs 297/507 cached. | [report](../evidence/v0.2.1/RESULTS.md) | Grant count not human workload. |
| C04 | Delayed/unavailable verification reduced early progress; outage final count conceals delay. | [report](../evidence/v0.2.1/RESULTS.md), [sensitivity](../evidence/v0.2.1/economic_summary.csv) | Synthetic ticks; no production service estimate. |
| C05 | Late-reconciliation 60 orders: selective immediate 56 legitimate dispatches by 14:00 vs global 12; both zero detected unauthorized effects. | [v0.3 summary](../evidence/v0.3/summary.csv), [history index](../evidence/v0.3/history-index.json), [report](../evidence/v0.3/RESULTS.md) | Single selected fixture, 60 newly offered orders, not R0. |
| C06 | Regular vs premium dispatch 47+9 vs 0+12; 58 vs 0 legitimate releases by noon. | Same as C05 | Release not dispatch; dispatch not delivery. |
| C07 | Separate stale-approval 60 fixture: cached/short each allowed same two unauthorized shipments; immediate check blocked both. | [report](../evidence/v0.3/RESULTS.md), [history index](../evidence/v0.3/history-index.json) | Two $3,000 orders; exposure not loss; no distinct dispatch recheck. |
| C08 | Grant count 6 vs 28 stale cached/short; no safety gain detected. | [v0.3 summary](../evidence/v0.3/summary.csv) | Scripted grants, not labor. |
| C09 | Outage vs immediate late-reconciliation 60: both release all 60 by 14:00, dispatch 29 vs 56. | [report](../evidence/v0.3/RESULTS.md) | Availability affects service; no measured downtime. |
| C10 | At assumed weights, global $3,480 vs selective $1,490, 57.2% lower modeled cost. | [economics](economics.md), [summary](../evidence/v0.3/summary.csv), [figure script](../tools/figures.py) | Derived illustration; no net ROI. |
| C11 | All 144 v0.3 histories reproduced byte-for-byte in archived repeat and assembly rerun. | [receipt](../evidence/verification/v03-replay-status.json), [history index](../evidence/v0.3/history-index.json) | Deterministic repeat, not independent empirical replication. |
| C12 | Current approval should be enforced at governed admission, with atomic check/admit or revalidation in real distributed design. | [architecture](recovery-architecture.md) | Architectural implication, not tested network race or distributed guarantee. |
| C13 | Of 58 early releases, 55 later ship. All dispatches follow reconciliation in the main case. In the unresolved fixture 55 ship while the hold persists. | [Summary](../evidence/v0.4/summary.csv), 57 and 129 | Distinguish dispatch time from release time. |
| C14 | A shared-resource hold ties 56 at late 60, but only 53 orders overlap. It ships 43 versus 55 at unresolved 60. | [Standard pairs](../evidence/v0.4/standard.csv) | Exploratory additional baseline. |
| C15 | Spare balances lead in eight, tie in five and trail in five. All five reversals are at 90. | [Standard pairs](../evidence/v0.4/standard.csv) | Different original loads change case mix. |
| C16 | Reordering late 90 favors the shared-resource hold in 21 of 30 sequences. | [Pairs](../evidence/v0.4/pairs.csv), 151–180 | Fixed mix, no incident frequencies. |
| C17 | Buffer, expedited space, priority and reconciliation time affect results. | [Results](../evidence/v0.4/RESULTS.md), 57–64 and 145–150 | Stress levels are assumptions. |
| C18 | 144 archived outcomes match supplementary checks. | [Rescore](../evidence/v0.4/rescore.csv), [tests](../experiments/v0.4/test_supplement.py) | Includes known violations. Replay cannot establish distributed safety. |
| C19 | Twelve extra net dispatches cost $780 more at unresolved 60 under selected weights. | [Costs](../evidence/v0.4/costs.csv), 129 at $150, 25% | Other service value and implementation costs excluded. |

For C05–C09 locate exact family/load/arm in summary and ordered compressed history chunk; verify fixture and event digest. For v0.2/v0.2.1, full per-history metrics and selected representative trace records are provided. Full original archives retained separately. Update register only following evidence review; never overwrite original results.
