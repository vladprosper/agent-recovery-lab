# A narrower hold sometimes ships more orders

15 December 2026 · Agent Recovery Lab v0.4 · synthetic comparisons · independent working research

At 9 a.m. a distributor stops the agent that sent an unconfirmed order to a warehouse. Everyone agrees to keep that order’s credit and stock reserved. The two selective policies disagree on whether other orders can use remaining balances on the same account or item. The global policy waits for the original outcome and full permission. Both selective policies can precheck at 9:30 and release at 9:35 under current approval checks.

## Which orders reach the carrier?

Each row covers the same 60 new orders within its scenario. Regular pickup at 1 p.m. requires release by noon. The 2 p.m. pickup takes eligible priority orders. All quantities are simulated. The original order is excluded.

| Evidence about original | Policy | Released by noon | Regular | Expedited | Total | Illustrative cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Absent at 12:30 | Global hold | 0 | 0 | 12 | 12 | $3,480 |
| Absent at 12:30 | Hold shared resources | 43 | 43 | 13 | 56 | $2,090 |
| Absent at 12:30 | Use spare balances | 58 | 47 | 9 | 56 | $1,490 |
| Unknown at 2 p.m. | Global hold | 0 | 0 | 0 | 0 | $2,100 |
| Unknown at 2 p.m. | Hold shared resources | 43 | 43 | 0 | 43 | $595 |
| Unknown at 2 p.m. | Use spare balances | 58 | 47 | 8 | 55 | $1,375 |

Source rows are comparisons 57 and 129 in [summary.csv](summary.csv). No invalid release or dispatch was detected in these six runs. The original archive contains deliberate stale-approval counterexamples in other arms.

**When evidence arrives at 12:30**, all dispatches follow reconciliation. With spare balances, 58 releases happen earlier and 55 of those orders ship. O051 is released after evidence at 12:30 and makes the expedited pickup. Global suspension starts prechecks at 12:35. Nine orders never clear release, 33 clear it but remain unfinished and six miss expedited eligibility. Only 12 ship. Both selective policies ship 56. Their overlap is 53. Only the shared-resource hold ships O048, O049 and O056. Only the spare-balance policy ships O001, O006 and O029.

**When the outcome remains unknown**, 55 actually ship under the outstanding hold. Using spare balances gains 15 orders and displaces three compared with the shared-resource hold. At $150 per expedited order and $35 per missed order, the 12 extra net dispatches cost $780 more. The $35 combines an assumed 25% chance of a $100 credit with ten minutes of handling at $60 per hour. Compare service obligations before pricing the choices. These are illustrative charges, excluding implementation and incident losses.

## Why the ranking changes

![Difference in legitimate dispatch counts by family and load](../../figures/v04-spare-balances.svg)

Across [18 standard comparisons](standard.csv), using spare balances ships more in eight, ties in five and ships fewer in five. All five reversals occur at load 90. In late reconciliation at 90, the shared-resource hold ships 60 versus 57. The first 60 jobs started require 1,200 versus 1,240 total preparation minutes. The policies feed different jobs into five slots. That observation alone does not isolate the effect of job duration.

![Distribution of differences over 30 reorderings](../../figures/v04-arrival-order.svg)

The [30 deterministic reorderings](pairs.csv) of that same late 90-order workload preserve the jobs and time slots. The shared-resource hold ships more in 21, ties in two and ships fewer in seven. The difference for spare balances ranges from −6 to +3 with a median of −1. This is a check on order sensitivity, not a population estimate. Varying the original load also changes the generated order mix.

## Other checks

| Change to late 60, one factor at a time | Global | Hold shared resources | Use spare balances |
| --- | ---: | ---: | ---: |
| Standard (57) | 12 | 56 | 56 |
| Six expedited spaces (58) | 6 | 49 | 53 |
| Ten-minute loading buffer (59) | 12 | 55 | 55 |
| Priority orders first after noon (61) | 16 | 56 | 56 |
| Evidence at 9:30 (145) | 56 | 56 | 56 |
| Evidence at 10:40 (147) | 43 | 56 | 56 |
| Evidence at 11:30 (148) | 27 | 58 | 56 |

Evidence at 11:30 lets the resource hold ship two more than the spare-balance rule. In this queue, an earlier permission to use a resource need not result in a higher dispatch count. Selection and scheduling deserve separate tests.

## Verification record
The extension contains 432 matrix histories including 54 standard runs, 18 clock runs and 90 permutation runs. Some settings intentionally repeat. All 540 passed the additional checks and had zero detected invalid releases or dispatches. No live agent, warehouse, network, identity provider or customer record was used.

[Rescoring](rescore.csv) matched archived stage outcomes in all 144 v0.3 histories, including the stale failures. The new engine matched the original event lists for all 36 common standard runs. During development one missing-pack mutation triggered a later slot error. The audit now attributes the defect to the missing completion before reassignment, preserves the earlier valid release and stops the run. Repeating after that diagnostic correction produced identical CSVs and journal bytes. All 16 supplement tests passed alongside 76 baseline tests on Python 3.12.16. [Reproduce and inspect](../../docs/supplement-v0.4.md).
