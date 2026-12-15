# Research questions and contribution

A kill switch can prevent additional agent actions; it cannot rewind systems of record, establish whether all remote commands completed, or decide which pending obligations may be retried. An order release may reserve credit and stock, initiate pick/pack work and create downstream commitments. Treating an absent receipt as failure can duplicate an effect; releasing reservations prematurely can double-allocate scarce resources. Conversely, placing every unrelated order on hold can cause missed deadlines even when there is evidence that it is eligible.

The research distinguishes three questions:
1. **Recovery scope:** after containment, how much independently eligible business work can proceed while an earlier uncertain obligation remains held?
2. **Recovery authority:** does a current permission to run imply current business authorization for a transaction? Does source verification reduce the modeled stale-approval failure, and at what service cost?
3. **Recovery economics:** what operational outcomes and costs change across strategies when capacity and deadlines are explicit?

## What existing engineering practice already provides

This is not a proposal to invent idempotence, compensation, leases, transaction recovery, scoped authorization, conditional writes or incident response. Established approaches are the baseline. The earlier refund experiment deliberately compares against a strong conventional policy (P2), not only global suspension. P4-A, a more elaborate dependency-aware grant strategy, failed to outperform P2 and incurred more scripted decisions. The negative finding is part of the research.

## Contribution at this stage

A reproducible way to compare permission scope and business-action verification under explicit synthetic faults and deadlines, using separate safety, service and cost measures. A simple recovery strategy may be preferable to a complex one if it achieves the same lawful work at lower coordination cost. More frequent grants may leave stale business evidence unchanged. Source verification can also defer lawful actions if delayed or unavailable.

No novel algorithm, production benefit, empirical reliability estimate or guarantee of distributed correctness has been established. Compare literature and stronger engineering baselines before asserting novelty.
