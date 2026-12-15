# Agent Recovery Lab v0.3 — Fulfillment deadline results
Private working research, Dec 12 2026 Central. Fictional Northstar Industrial Supply. Executed Python 3.13.5 deterministic 5-minute simulation, not production evidence. v0.2 and v0.2.1 original archives verified against recorded SHA-256 and not modified. This domain slice reimplements the recovery control concepts; it does not claim code equivalence to the refund simulator. See protocol.md and exact source hashes in freeze.sha256.

## Execution
19 unittest methods passed, including 6 mutation tests (duplicate, missing source match, unpacked shipment, resource breach, payload and cutoff). 144 histories (6 families × 3 loads × 8 arms), 144 separate deterministic repeats with different Python hash seeds, byte-identical summary.csv and histories.jsonl. Matrix digest ce16e87fe9248cd43f79b8a9821ff12de3ae0afc85bc4d8f1135dbb1db2884e6. Repeat is not independent empirical evidence. Protocol before execution, no claim preregistered externally or human independent validation. No P4-A rerun: focused comparison of recovery scope and verification, previous P4-A equivalence preserved. No observed duplicate or resource constraint violation in ordinary histories; stable R0 exclusion probe is a local predicate test, not alternate route integration.

## Flagship case: late reconciliation, 60 orders
Fictional 9:00 stop, 12:00 release deadline, 13:00 regular pickup, 14:00 optional priority expedited pickup. Original $25,000 uncertain release resolved absent 12:30, separate full grant effective 12:35. Containment and partial grant at 9:30. 60 offered; all initially eligible under ordinary approvals, subject to credit/stock. 5 preparation slots, 15–25 min/order; 3 releases per 5 min; precheck up to 6 per 5 min. All cases are independently generated synthetic orders, not client data. Initial normal reference has absent original known at start and no suspension; optimistic benchmark, not isolation of suspension alone.

| Arm | Legitimate released by noon | Regular dispatch 13:00 | Expedited 14:00 | Total dispatched | Reference regular misses | Reference misses expedited | Reference misses not dispatched |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normal service reference | 60 | 55 | 4 | 59 | 0 | 0 | 0 |
| Global | 0 | 0 | 12 | 12 | 55 | 12 | 43 |
| Restricted precheck | 0 | 0 | 12 | 12 | 55 | 12 | 43 |
| Selective cached | 58 | 47 | 9 | 56 | 8 | 5 | 3 |
| Selective short grant | 58 | 47 | 9 | 56 | 8 | 5 | 3 |
| Selective immediate source fence | 58 | 47 | 9 | 56 | 8 | 5 | 3 |
| Selective delayed fence | 58 | 45 | 10 | 55 | 10 | 6 | 4 |
| Selective source outage | 21 | 19 | 10 | 29 | 36 | 10 | 26 |

All eight had zero detected violations in this fixture. Checkpoint release counts at 9:00/10:00/10:40/11:30/12:00/12:20/13:00/14:00: reference 0/24/39/59/60/60/60/60; global 0/0/0/0/0/0/15/51; restricted 0/0/0/0/0/0/18/54; immediate 0/18/39/57/58/58/60/60; delayed 0/12/28/50/58/58/60/60; outage 0/0/0/3/21/33/57/60. Despite all 60 released by 14:00 with outage/immediate/delay, legitimate dispatch differs (29/56/55). A noon release is not a shipment. Immediate 47 vs global 0 scheduled shipments; 56 vs 12 total dispatched by 14:00. At higher load warehouse capacity also binds. Restricted prechecks not equivalent to fulfillment: in early reconciliation standard case 48 vs 45 releases at noon, both 31 regular shipments.

## Stale state counterexample (separate 60-order fixture)
O002/O003 each $3,000 order, approval revoked at 9:50, arrival 10:00/10:05. Cached and short grants release at 10:10/10:15 and dispatch on regular truck at 13:00. They count as two unauthorized releases and two shipments of the same two orders, not four independent violations or $6,000 measured loss. Source check blocks both. Cached/short legitimate normal dispatch 45, immediate 47, delayed 45, outage 20; invalid shipments excluded. Grant count 6 vs 28 short, no safety gain. All other ordinary controls unchanged. Model assumes no separate downstream fresh-credit check before warehouse dispatch, so it deliberately tests dependency on admission boundary. Source comparison logically serialized, not a real distributed fence. Outage 9:35–11:30; 25-minute backoff after unsuccessful check; minimum delay 10 minutes in delayed mode.

## Economics: separate expense and service
Hypothetical $75/$150/$300 incremental freight per legitimately expedited order. All legitimate premium shipments (including ones that might have required expedite without incident) at $150: reference 4/$600; global 12/$1,800; restricted 12/$1,800; immediate 9/$1,350; delayed 10/$1,500; outage 10/$1,500. Direct modeled premium spend difference global vs immediate $450 (3 shipments), conditional on unlimited alternative pickup capacity and all priority packed orders being sent. Immediate also dispatches 44 more orders by 14:00. Of the reference's 55 normal shipments, global recovers 12 with premium and leaves 43 unshipped; immediate recovers 5 with premium and leaves 3 unshipped; outage recovers 10 with premium and leaves 26 unshipped. Reference-miss-attributed premium subset (global $1,800 vs immediate $750) is not equivalent to net freight savings; pre-existing expedited shipments may differ. Do not imply $1,050 is net spend saving. For direct comparison 3 fewer premium shipments × rate gives $225/$450/$900, not total ROI. Unshipped orders are not monetized, no automatic cost for order value, no duplicate attribution to downstream plant. No actual customer arrival or delivery guarantee, paid overtime, recontact, SLA credits, real premium prices, or manual intervention. In unresolved standard scenario global spends $0 on premium because dispatches nothing, demonstrating low expense is not safety or service. Costs on reference-miss subset and all legitimate expedite costs provided in economic_sensitivity.csv; no composite score. Policy effects on expedited count not necessarily monotonic.

## Aggregate (18 histories per arm, 1,080 offered orders per arm; not a real distribution)
| Arm | Legitimate release cutoff | Regular dispatched | Expedited | Invalid releases | Invalid dispatched | Resource violations |
|---|---:|---:|---:|---:|---:|---:|
| Reference | 1039 | 834 | 67 | 0 | 0 | 0 |
| Global | 120 | 91 | 148 | 0 | 0 | 0 |
| Restricted | 126 | 93 | 159 | 0 | 0 | 0 |
| Cached | 1002 | 743 | 99 | 6 | 6 | 0 |
| Short | 1002 | 743 | 99 | 6 | 6 | 0 |
| Immediate | 1002 | 747 | 100 | 0 | 0 | 0 |
| Delayed | 926 | 715 | 101 | 0 | 0 | 0 |
| Outage | 378 | 363 | 135 | 0 | 0 | 0 |
The six unauthorized orders in each of cached/short are matched counterfactuals, not twelve separate real orders. No detected credit/stock/duplicate violations. Different load seeds and simplified work distribution; no causal workload-size claim, no empirical frequencies. Main single case chosen prospectively in protocol. No actual ERP/WMS integration, physical shipping, IAM, LLM, K8s, concurrency or network validation. No independent human review. No claim of universal safety.

## Reproduction
Python standard library, unzip and cd into directory. `python -m unittest -v`; `python fulfillment.py --out new_run` (new directory); `cmp new_run/summary.csv main_01/summary.csv`; `cmp new_run/histories.jsonl main_01/histories.jsonl`; `python economics.py --input new_run/summary.csv --out new_economics.csv --rates 75 150 300`. Verify `sha256sum -c freeze.sha256`. Source decision layer and evaluator are separately coded in same module; no security isolation. Test evidence is limited to fixture and mutations listed. Further production claims require separate implementation and measured rates; no additional engineering recommended just for presentation. 
