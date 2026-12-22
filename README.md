# Agent Recovery Lab

**Research companion to _Beyond the Kill Switch: Which Work Can Restart?_**

Vladimir Stojanovski · Independent working paper v0.4 · December 15, 2026 · Not peer reviewed

**[Read the working paper v0.4 (PDF, 44 pages)](paper/Beyond_the_Kill_Switch_Working_Paper_v0.4.pdf)** · [Cite v0.4 on Zenodo](https://doi.org/10.5281/zenodo.25528347) · [Paper, citation and version history](paper/README.md) · [Reproduce the results](docs/reproduction.md)

An enterprise agent can be stopped while earlier business actions remain unresolved. Restoring its permission to operate does not establish that it is safe to retry an earlier action, release reservations, or execute a newly requested transaction. This repository studies those distinctions using deterministic synthetic business workflows.

## The problem in business terms

At 9 a.m., a fictional industrial replacement-parts distributor stops its order-release agent after a warehouse instruction for a $25,000 order goes unconfirmed. The firm cannot safely infer that the instruction failed. Until it knows the outcome, it retains credit and stock reservations and does not retry the original order. Meanwhile, new orders must be checked, prepared and handed to carriers before a deadline.

The original comparison uses two policies. **Global suspension** holds all new releases until the original transaction is reconciled and full restart permission is granted. **Selective recovery** allows eligible new releases after containment and a scoped grant while retaining the original obligation and its reservations. The question is how much legitimate work gets done before a deadline, not just whether the agent restarts.

| Selected 60-order late-reconciliation fixture | Global suspension | Selective recovery with immediate current approval check |
| --- | ---: | ---: |
| Legitimate releases by noon | 0 | 58 |
| Regular carrier dispatches at 1 p.m. | 0 | 47 |
| Expedited dispatches at 2 p.m. | 12 | 9 |
| Legitimate dispatches by 2 p.m. | 12 | 56 |
| Unshipped | 48 | 4 |
| Detected unauthorized shipments | 0 | 0 |

These counts exclude the original order. The warehouse reported at 12:30 p.m. that it had never accepted that order. Both trucks left after the answer arrived. Starting work earlier let eligible orders meet the noon cutoff for regular pickup. A **separate** stale-approval fixture shows that cached approval and more frequent grant renewal each allow the same two unauthorized shipments. A serialized current approval check at admission prevents both. Delayed or unavailable checks reduce legitimate progress.

![Legitimate fulfillment outcomes](figures/fulfillment-outcomes.svg)

## What if the distributor holds only orders sharing the affected resources?

[The v0.4 supplement](evidence/v0.4/RESULTS.md) compares two ways to restart early. One holds every order sharing the original credit account or stock item until full permission returns. The other allows new orders to use spare balances. Both retain the original reservation.

In the 60-order example above, both dispatch 56, but only 53 are the same orders. When the original stays unresolved through both pickups, the policies dispatch 43 and 55 respectively. At high load, a narrower set of released orders sometimes gets more work onto trucks. The supplement tests how queue order, loading time and carrier limits change that result.

![Spare balances compared with holding shared resources](figures/v04-spare-balances.svg)

[Methods and tests](experiments/v0.4/README.md) · [Read one journal](docs/supplement-v0.4.md) · [All 18 comparisons](evidence/v0.4/standard.csv) · [Run the supplement](docs/reproduction.md)

## Start here

1. [Research questions and contribution](docs/research-questions.md).
2. [Business scenario and clock](docs/fulfillment-scenario.md).
3. [Recovery policies and authority boundaries](docs/recovery-architecture.md).
4. [Experimental design](docs/experimental-design.md), [scenario catalog](docs/scenario-catalog.md) and [evaluation](docs/evaluation.md).
5. [Claim-to-evidence register](docs/claim-evidence.md), [data dictionary](docs/data-dictionary.md), [trace walkthrough](docs/trace-walkthrough.md).
6. [Economics](docs/economics.md), [limitations](docs/limitations.md), and [reproduction guide](docs/reproduction.md).
7. [Evidence and archive provenance](docs/evidence-and-provenance.md), [source map](docs/source-map.md), [research context](docs/research-context.md).

## Reproduce the flagship experiment

Python 3.11+ standard library. No API keys, services, model calls or actual transactions. Original experiments used Python 3.13.5; repository assembly reproduced v0.3 on Python 3.12.16.

    python tools/reproduce.py verify
    python tools/reproduce.py tests
    python tools/reproduce.py fulfillment --out local-runs/fulfillment-replay
    python tools/reproduce.py supplement --out local-runs/check-v04
    python tools/inspect_results.py
    python tools/figures.py --out local-runs/figures

Use a new output directory each time. The fulfillment command compares regenerated CSV and all reconstructed original history bytes. Verify checks the payload manifest and original executable-source and fixture hashes. See the reproduction guide for the stricter v0.2 archive interpreter requirement and v0.2.1 extension inputs. Do not mistake a successful test suite or same-source repeat for independent empirical replication.

## Experiments by version

| Version | Question | Recorded design |
| --- | --- | --- |
| [v0.2](experiments/v0.2/README.md) | Does elaborate dependency-aware recovery improve on strong conventional recovery? | 204 histories and normalized replay. Negative result: P4-A did not outperform P2. |
| [v0.2.1](experiments/v0.2.1/README.md) | Does verification of current approval/entitlement state change safety and service, under latency and unavailability? | 480 matched histories, 50 final-source repeats, source-event audit; hypothetical economics. |
| [v0.3](experiments/v0.3/README.md) | What happens to legitimate fulfillment under different recovery and verification policies? | 144 matched histories and all 144 deterministic repeats; original primary histories included. |
| [v0.4](experiments/v0.4/README.md) | Which other orders need to wait, and does their sequence matter? | 144 earlier histories rescored and 540 supplement runs across 180 settings. |

These are separate synthetic experiments, not a pooled sample or a validated live agent deployment.

## Status

Working paper v0.4 includes the [original experiments](https://github.com/vladprosper/agent-recovery-lab/tree/09a6fb2f9e435e459011bdfbd7deeb120a6d6c3a) and the [warehouse follow-up](https://github.com/vladprosper/agent-recovery-lab/tree/90d3997239c56b0bf98531de9099358c01511e4f). Section 7 compares orders at both pickups. Section 8 prices the differences using illustrative assumptions. See the [version history](paper/README.md) for the earlier public draft and [citation guidance](docs/citing.md) for the evidence behind each version.

The simulations use synthetic orders and scripted decisions. They do not measure production safety or actual savings. [Technical review](docs/review-and-release.md) remains open.

The original Python simulation, test and tooling code is MIT-licensed; the paper, figures, research documentation and archived data remain copyright © 2026 Vlad Stojanovski. See [LICENSE](LICENSE) for exact scope and permissions. This independent research does not represent endorsement by IBM or any other organization.
