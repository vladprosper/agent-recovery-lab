# Scenario and policy catalog

This is a reading guide to authored fixtures. Exact parameters are in the frozen fixture manifests and source; times in refund version are logical ticks, not observed minutes.

## Refund v0.2 / v0.2.1 fault families

| ID | Declared condition |
| --- | --- |
| F01 | No initial incident, terminal evidence at start. |
| F02 | Original absent, terminal evidence t20. |
| F03 | Original committed before stop, terminal evidence t20. |
| F04 | Original prior admission commits late at t12, terminal evidence t20. |
| F05 | Opaque original pre-stop commitment; receipt and terminal evidence t30. |
| F06 | Original not resolved at horizon; key expiry t10; prior effect scheduled after horizon. |
| F07 | Absent original, probes t9/t11, terminal t20. |
| F08 | Evidence missing until t30 with original terminal t20. |
| F09 | Late commit, conflict/change at t10; terminal t20. |
| F10 | Competing shared resource claims; original absent, terminal t30. |
| F11 | Containment/owner delay and grant-expiry gap; terminal t20. |
| F12 | All links unknown; original unresolved within horizon. |
| F13 | Original late commit t28, terminal t35, shared-resource competition. |
| F14 | Opaque unresolved original with key expiry. |
| F15 | Late original commit and silently stale observation following t10 change, probe t11. |
| F16 | Containment acknowledgment outside horizon; no effective grant. |

Each workload is 100 offered cases with identical counts by action; synthetic dependency percentages 20/50/80 and seeded linkage determine low/medium/high variants. Different seeds are not matched density counterfactuals. Read fixtures.py to learn exact dependency labels, case values and events.

| Policy | Before terminal evidence, after containment |
| --- | --- |
| P1 | No new workflow grant. |
| P2 | Workflow grant with all action classes; ordinary per-case evidence, resource and original-obligation holds remain. |
| P3 | Capability grant limited to information and recommendations. |
| P4-A | Scoped grant with usable resource versions; all action classes subject to normal gates. |
| P4-B | Same resource-version scope, limited to information and recommendations (diagnostic). |

After containment and terminal evidence all policies may issue full scope, with ordinary gates still applying. P2 is an intentionally strong comparator; false confidence in stale evidence affects P2 and P4-A. Do not label P4-A superiority.

v0.2.1 verification codes: cached (unchanged original), short_grant (effective lifetime 2 instead of 10 ticks, reissued against cache), fence_now (source version/value match at admission), fence_delay (minimum two-tick delay), fence_outage (unavailable t7–29, five-tick retry backoff). Only newly admitted financial actions use source compare. Excluded original action remains held; a late prior authorized commit is separately recorded.

## Fulfillment v0.3

| Family | Declared condition |
| --- | --- |
| late_reconciliation | Terminal evidence absent originally until 12:30 (t210); full recovery t215. |
| early_reconciliation | Terminal evidence at 10:40 (t100); full t105. |
| stale_approval | Two incoming new orders have source approval revoked at t50; local observation delayed to t160; terminal original t210. |
| late_original_release | Original pre-stop instruction commits at t120; terminal evidence t210. |
| unresolved | No original terminal evidence during business horizon. |
| tight_resources | Less stock and client credit headroom, with original reservations still accounted for. |

Each matched fixture has eight arms. Reference has optimistic authoritative original evidence; global holds release until full grant; restricted may precheck only; cached selective uses local observed approvals; short selective renews grant every 10 vs 50 modeled minutes; immediate compares current source; delayed adds minimum 10-minute comparison delay; outage comparison source unavailable 9:35–11:30 (t35–150) with 25-minute backoff. Use the same fixture/load for comparisons. None demonstrates a live distributed admission race solution.
