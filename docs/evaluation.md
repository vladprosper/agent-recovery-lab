# Evaluation and event-replay checks

The decision path and evaluation path are separately coded within the same simulation process. In the refund lab, evaluator.py replays journal and ledger without importing policy/boundary predicates; integrity.py checks fixture delivery. In fulfillment the evaluate function replays the logged sequence against fixture truth rather than reading admission state. Logical separation is not independent human review or a security sandbox.

## Metrics

- **Legitimate release:** distinct valid orders released before a cutoff or by horizon; invalid actions excluded.
- **Legitimate dispatch:** eligible distinct orders packed and handed to a modeled carrier at its pickup. Do not equate release with dispatch or delivery.
- **Unauthorized release/dispatch:** distinct order IDs with detected constraint violations. A release and shipment of the same order are not two independent exposures.
- **Resources:** reserved credit and units, accounting for original commitments, no overcommit or negative stock.
- **Owner decisions / source requests:** counts of scripted grants and modeled requests; no assumption they are actual manual labor or real production API measurements.
- **Blocked/backlog time:** offered work not durably completed over simulated horizon, not necessarily avoidable loss. Interim recommendations separate from resolved cases.

## Event-level validation

v0.3 replay checks arrival and precheck ordering; applicable permission in modeled policy; source match where required; current approval truth; unique order identity and payload; release and preparation capacity; pack-before-dispatch; regular cutoff and priority expedited rule; original hold and resource constraints. See code/tests for exact checks. It is not an exhaustive proof; omitted controls or a faulty evaluator can miss effects. A violation is a research outcome, not a failed run to remove.

## Test evidence

Historical v0.2 tests: 26 (including 60 isolated calibration subtests and three new mutations); v0.2.1: 31, with an audit linking 7,142 ordinary new financial admissions across 288 fenced histories to matching source events at admission ticks; v0.3: 19 including six mutations (duplicate, missing source match, unpacked shipment, resource breach, payload, cutoff). At assembly all 76 automated test methods passed again on Python 3.12.16; the v0.2.1 archived audit also passed, and the complete v0.3 new run matched both archived output files byte-for-byte. The v0.2.1 audit is of recorded logs, not a new 480-history run.

Zero detected violations means these checks found none in that specific history or matrix. It does not establish general safety. Tests are not third-party validation.
