# Recovery economics: explicit assumptions and sensitivity

A business needs both safety and service. Comparing only dollars can reward doing nothing: in the unresolved global-suspension scenario no orders dispatch and no premium freight is spent. Do not collapse safety and service into a single cost score.

## Selected fulfillment fixture (60 new orders)

Use late-reconciliation global vs selective/immediate. The frozen experiment records 12 vs 9 legitimate expedited orders, 48 vs 4 unshipped. Broader economics is separate post-processing, with an assumed $150 premium per legitimately expedited shipment, 25% of unshipped orders incurring a $100 service credit, and 10 additional staff-handling minutes per unshipped order at $60/hour loaded labor. Priority designation is not SLA membership; 25% is a proportional sensitivity, not an observed breach rate or fixed covered set.

| Cost category | Global | Selective immediate | Difference |
| --- | ---: | ---: | ---: |
| All legitimate premium freight | $1,800 | $1,350 | $450 |
| Illustrative contractual credits | $1,200 | $100 | $1,100 |
| Staff handling equivalent | $480 | $40 | $440 |
| Total modeled cost | $3,480 | $1,490 | $1,990 |

Conditional modeled reduction: 1,990 / 3,480 = 57.2%. Labor equivalent is potential staff capacity, not necessarily reduced paid hours. No implementation or verification infrastructure cost is included, so not net ROI. Do not count additional manual fallback both as avoided labor and as improving counterfactual outcomes. No manual fallback modeled.

For premium rate p, coverage fraction f, credit c, incremental handling minutes m, and hourly rate h: difference = 3p + 44fc + 44mh/60. Freight-only difference at p=150 is $450. The archived economic_sensitivity.csv distinguishes **all legitimate expedite spend** from expedited shipments attributable to a missed reference regular dispatch; these are different quantities. $1,050 is not net freight savings.

![Illustrative costs](../figures/economic-comparison.svg)

We still have not assigned any economic value to lost sales, reputational damage, client manufacturing downtime or the value of the unshipped goods themselves.

## Earlier refund study

v0.2.1 models hypothetical unrecovered funds, remediation, scripted oversight fraction, unfinished case-ticks and source-request price. Unresolved exposure is not loss. Modeled P2 immediate check outperformed cached by $53.95 under one illustrative set of inputs, with a per-check break-even around $0.0548. Delay/outage raised modeled backlog costs even while no unauthorized effects were detected. These depend on assumed case/tick weights, recoverability and labor, not actual rates, service guarantees or ROI. See [assumptions](../experiments/v0.2.1/assumptions.json), [results](../evidence/v0.2.1/RESULTS.md), and [CSV](../evidence/v0.2.1/economic_summary.csv).

An obligatory safety control is not optional merely because estimated financial return is negative. Compare service/economic outcomes among acceptable strategies separately.
