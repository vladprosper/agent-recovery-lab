# Recovery authority and logical architecture

The simulator represents logical boundaries, not a deployed service mesh or network. In an implementation a control plane should distinguish agent readiness from the business authority to admit each action.

    Agent/workflow -> Governed admission -> Warehouse release -> Pick/pack -> Carrier
                          ^
           Scope/containment grant, reconciliation hold,
           credit/approval and inventory reservation
                          |
    Event journal <---- Admission and downstream events
          |
    Separately coded replay evaluator

The diagram is a proposed logical architecture. In v0.3 source comparison and admission are serialized in one Python loop. It does not implement independent services or demonstrate distributed atomicity.

## Recovery scope

- **Global suspension:** no new order admission until R0 is terminal and full recovery permission effective. Later order-specific approvals and constraints still apply.
- **Restricted precheck:** permits independent preparatory checks after containment, but no releases until full permission. Preparation here means precheck, not physical picking.
- **Selective recovery:** admits eligible new obligations after containment and scope authorization, retaining R0's hold and credit/stock reservations.
- **Normal reference:** optimistic benchmark with initial authoritative original resolution where available, not a pure estimate of suspension effect.

## Permission and approval are distinct

A current owner grant identifies whether the workflow may operate in a certain mode. Transaction admission also needs a distinct valid order, current approval, available stock and credit, and appropriate scope. In the stale-approval fixture, approval is revoked at 9:50; the observed projection remains true until 11:40. Cached and short-grant arms release two $3,000 orders at 10:10 and 10:15, which dispatch at 1 p.m. Both histories contain the same two counterfactual orders, not four incidents. A current source comparison blocks them. The short-grant arm renews permission more often but not the business evidence.

## Implementation implications (not validated deployment)

In an actual ERP/WMS workflow, use durable obligation IDs, idempotency where appropriate, authoritative terminal evidence, conservative resource accounting and scoped grants. Distinguish permission to perform the action from execution and actual business completion. A separate API check followed by an unconditional side-effecting call may admit a transaction after approval changed: a time-of-check/time-of-use window. Consider transactional conditional admission, version fencing or revalidation at the execution boundary according to the actual system's guarantees. The simulation assumes serialized admission; it has no independent warehouse credit recheck at dispatch. Revocation after admission needs separate policy and evidence.
