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

For C05–C09 locate exact family/load/arm in summary and ordered compressed history chunk; verify fixture and event digest. For v0.2/v0.2.1, full per-history metrics and selected representative trace records are provided. Full original archives retained separately. Update register only following evidence review; never overwrite original results.
