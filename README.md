# Agent Recovery Lab

**What should a business do after an AI agent is stopped but its last transaction is still unresolved?**

A fictional replacement-parts distributor stops its order-release agent at 9 a.m. because the warehouse never confirmed a $25,000 instruction. The company cannot assume the instruction failed: retrying might create a second shipment, and releasing its stock or credit reservations could double-allocate resources. Meanwhile, 60 new orders arrive and two trucks have deadlines that afternoon.

In one controlled simulation, waiting for confirmation lets the distributor ship 12 of the 60 new orders. Two rules for resuming eligible work earlier each ship 56. Only 53 are the same orders, and one rule incurs $600 more in illustrative costs.

For the warehouse supervisor and finance team, the question is which customer commitments can still be met without jeopardizing the original order. Restarting the agent does not settle it.

**[Read the revised working paper v0.6 (Zenodo, 44 pages)](https://doi.org/10.5281/zenodo.25863246)** · [Original v0.4 PDF](paper/Beyond_the_Kill_Switch_Working_Paper_v0.4.pdf) · [Cite v0.4 on Zenodo](https://doi.org/10.5281/zenodo.25528347) · [Paper and version history](paper/README.md) · [Reproduce the results](docs/reproduction.md)

Vladimir Stojanovski · Independent working paper, first published December 15, 2026; editorial revision January 1, 2027 · Not peer reviewed. All experiments use deterministic synthetic workflows and scripted decisions, not live AI agents, warehouses or customer records.

## Three ways to resume work

All three policies protect the original order and its reservations while its outcome is unknown. They differ in how much *new* work they permit.

- **Global suspension:** Wait until the original transaction is reconciled and the agent has full restart permission.
- **Hold shared resources:** After containment and a scoped grant, admit eligible new orders, but hold any that share the original stock item or credit account until full restart permission returns.
- **Use verified spare balances:** Also admit eligible orders that share an affected resource if the available balance is sufficient without touching the original reservation.

The selective policies require order-specific authorization and current stock/credit checks at admission in the simulation. A scoped grant alone does not prove these checks will hold in a real distributed system.

### One workload, different orders and costs

New orders must be released by noon and packed to catch the regular 1 p.m. carrier. Eligible priority orders can also catch an expedited 2 p.m. pickup. Here, the warehouse confirms at 12:30 that the original instruction was never accepted. Both trucks depart after that confirmation; the selective rules gained time to begin preparing orders earlier.

| Policy | Dispatches (regular + expedited) | Illustrative cost |
| --- | ---: | ---: |
| Global suspension | 12 (0 + 12) | $3,480 |
| Hold shared resources | 56 (43 + 13) | $2,090 |
| Use spare balances | 56 (47 + 9) | $1,490 |

All three face the same 60 new orders, excluding the original order. None, 43 and 58 respectively clear release by noon; 48, 4 and 4 fail to reach a truck. No invalid release or dispatch was detected in these three simulated runs.

Source: [v0.4 results](evidence/v0.4/RESULTS.md), comparison 57. Dispatch means carrier handoff, not delivery. Cost assumes an extra $150 per expedited shipment and $35 per missed order (modeled service credits and handling); implementation and incident losses are excluded. These are illustrative charges, not actual savings.

The two selective rules share 53 dispatched orders; each ships three that the other misses. The lower-cost rule is not necessarily preferable if the other rule serves a customer with a more urgent commitment. In a separate simulation where the original outcome remains unknown through both pickups (comparison 129), the selective rules dispatch 43 and 55, with the more permissive rule costing $780 more under the same assumptions. The choice can reverse in another workload. In one 90-order simulation with late confirmation, holding shared resources ships 60 orders while using spare balances ships 57. The five packing slots receive a different mix of jobs; the simulation does not isolate job duration as the cause.

![Difference in legitimate dispatches across the v0.4 standard scenarios and workload sizes](figures/v04-spare-balances.svg)

[Read the full v0.4 comparisons](evidence/v0.4/RESULTS.md) · [Original v0.3 two-policy chart](figures/fulfillment-outcomes.svg) · [All 18 standard comparisons](evidence/v0.4/standard.csv) · [Read one journal](docs/supplement-v0.4.md)

## What the control must protect

A separate stale-approval fixture shows why increasing the frequency of agent-grant renewal is insufficient. Cached approval and more frequent grant renewal each let the same two revoked orders ship. A serialized current-approval check at admission prevents both in that fixture; delayed or unavailable checks reduce legitimate progress. The simulator does not establish that independent finance and warehouse services can enforce the same condition atomically in production.

The earlier refund experiment also has a negative result worth keeping: elaborate dependency-aware recovery did not outperform a strong conventional selective baseline in the controlled comparison. A business should test what its existing workflow or manual fallback can already do.

See [recovery architecture and authority boundaries](docs/recovery-architecture.md), [claim-to-evidence register](docs/claim-evidence.md), and [limitations](docs/limitations.md).

## Try it locally

Python 3.11+ standard library. No API keys, services, model calls or actual transactions. From the repository root:

```sh
python3 tools/reproduce.py verify
python3 tools/inspect_results.py
python3 tools/reproduce.py tests
```

The first command checks the covered package hashes and original recorded evidence. The second prints archived v0.3 late-reconciliation results for 60 orders, including global and selective/current-check arms. The third exercises the existing test suites. The [v0.4 results table](evidence/v0.4/RESULTS.md) and [data](evidence/v0.4/standard.csv) show the additional shared-resource and spare-balance comparison without rerunning it.

For exact deterministic reproduction of the saved v0.3 and v0.4 results, use fresh output folders:

```sh
python3 tools/reproduce.py fulfillment --out local-runs/fulfillment-replay
python3 tools/reproduce.py supplement --out local-runs/check-v04
python3 tools/figures.py --out local-runs/figures
```

Original experiments used Python 3.13.5; repository assembly reproduced v0.3 on Python 3.12.16. The [reproduction guide](docs/reproduction.md) describes the stricter v0.2 archive interpreter requirement, v0.2.1 extension inputs, and evidence comparisons. A successful test suite or same-source replay is not independent empirical replication.

## Find the material you need

- **Business and enterprise architects:** [scenario and clock](docs/fulfillment-scenario.md), [recovery policies](docs/recovery-architecture.md), [economics](docs/economics.md), [limitations](docs/limitations.md).
- **Engineers and evaluators:** [experimental design](docs/experimental-design.md), [scenario catalog](docs/scenario-catalog.md), [evaluation](docs/evaluation.md), [trace walkthrough](docs/trace-walkthrough.md), [data dictionary](docs/data-dictionary.md).
- **Researchers and reviewers:** [research questions](docs/research-questions.md), [claim-to-evidence register](docs/claim-evidence.md), [provenance](docs/evidence-and-provenance.md), [source map](docs/source-map.md), [research context](docs/research-context.md).
- **All documentation:** [index](docs/INDEX.md).
- **Practical planning aid:** [AI Agent Recovery Review skill](skills/ai-agent-recovery-review/SKILL.md). This is a review aid, not permission to operate production systems.

## Experiments by version

| Version | Question | Recorded design |
| --- | --- | --- |
| [v0.2](experiments/v0.2/README.md) | Does elaborate dependency-aware recovery improve on strong conventional recovery? | 204 histories and normalized replay. Negative result: P4-A did not outperform P2. |
| [v0.2.1](experiments/v0.2.1/README.md) | Does verification of current approval/entitlement state change safety and service, under latency and unavailability? | 480 matched histories, 50 final-source repeats, source-event audit; hypothetical economics. |
| [v0.3](experiments/v0.3/README.md) | What happens to legitimate fulfillment under different recovery and verification policies? | 144 matched histories and all 144 deterministic repeats; original primary histories included. |
| [v0.4](experiments/v0.4/README.md) | Which other orders need to wait, and does their sequence matter? | 144 earlier histories rescored and 540 supplement runs across 180 settings. |

These are separate synthetic experiments, not a pooled sample or a validated live agent deployment.

## Status and citation

Working paper v0.4 includes the [original experiments](https://github.com/vladprosper/agent-recovery-lab/tree/09a6fb2f9e435e459011bdfbd7deeb120a6d6c3a) and the [warehouse follow-up](https://github.com/vladprosper/agent-recovery-lab/tree/90d3997239c56b0bf98531de9099358c01511e4f). Section 7 compares orders at both pickups. Section 8 prices the differences using illustrative assumptions. See the [version history](paper/README.md) for the earlier public draft and [citation guidance](docs/citing.md) for the evidence behind each version.

The simulations do not measure production safety or actual savings. [Technical review](docs/review-and-release.md) remains open.

The original Python simulation, test and tooling code is MIT-licensed; the paper, figures, research documentation and archived data remain copyright © 2026 Vlad Stojanovski. See [LICENSE](LICENSE) for exact scope and permissions. This independent research does not represent endorsement by IBM or any other organization.
