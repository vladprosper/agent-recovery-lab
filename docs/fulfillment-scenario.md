# Fulfillment scenario and modeled business clock

The distributor and all clients, inventory and orders are fictional. The simulator tracks six client credit accounts, five inventory SKUs, 30/60/90 offered new orders, and a prior uncertain $25,000 order R0. Monetary values are synthetic commitments, not actual losses. Credit represents transactional headroom; stock is units. R0's credit and two units are reserved at the start. A verified absent result releases both reservations; a confirmed prior commitment retains the consumed amounts. Do not automatically retry R0.

| Clock | Event in late-reconciliation fixture |
| --- | --- |
| 9:00 | Agent stopped; original release uncertain; reservations retained. |
| 9:30 | Scoped recovery grant in selective arms after modeled containment. Restricted arm can precheck only. |
| Through 11:30 | New orders arrive. |
| 12:00 | Internal regular-carrier release cutoff. |
| 12:30 | Terminal evidence certifies original release absent. |
| 12:35 | Full restart grant effective (separate from terminal evidence). |
| 1:00 | Regular pickup; orders must already be packed and released by cutoff. |
| 2:00 | Expedited pickup for eligible priority orders already packed. |

The source uses five-minute discrete intervals (t=0 is 9:00, t=300 is 14:00). Preparation capacity is five parallel slots; each order takes 15–25 modeled minutes. Up to six prechecks and three releases occur per five-minute step. A precheck must precede admission. The warehouse performs FIFO picking; a release is not a packed order or a carrier handoff. Priority flag is not a contractual SLA assignment. Expedited pickup capacity is assumed unlimited. Actual delivery is not modeled.

At 60 orders, matched selective/immediate and global arms share the same workload, original outcome, credit, stock and physical constraints. The global arm cannot release by noon, loses regular carrier access, and dispatches 12 legitimately via expedited pickup. The selective arm releases 58 by noon, dispatches 47 regular and 9 expedited (56 total). Both have zero detected unauthorized effects in the selected fixture. Outage and delay are separate configurations.

## What constitutes an incident

A downstream operation was admitted before containment; its later effect is not automatically an unauthorized new action. Evidence that the agent is stopped is distinct from evidence that the remote side effect did or did not occur. The design holds R0 throughout uncertainty and preserves associated exposure so other work cannot assume it has been freed. An absent terminal record must not be inferred from a timeout. No human/manual overflow path is modeled.

For exact modeled parameters and family differences see [protocol](../experiments/v0.3/protocol.md), [source](../experiments/v0.3/fulfillment.py), and [results](../evidence/v0.3/RESULTS.md).
