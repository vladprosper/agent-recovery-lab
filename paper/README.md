# Beyond the Kill Switch: Which Work Can Restart?

**Simulating AI agent recovery while a transaction is unresolved**

Vlad Stojanovski · Public working paper v0.2 · December 15, 2026

[Read the 40-page PDF](Beyond_the_Kill_Switch_Working_Paper_v0.2.pdf)

This independent working draft is open to technical review. It has not been peer reviewed, and does not represent IBM research or a production implementation.

## What the paper examines

A fictional replacement-parts distributor stops its agent after receiving no confirmation for a $25,000 order. New orders must still reach the carrier while the original stock and credit commitments are unresolved. Three deterministic simulation studies examine what can restart, what must remain on hold and what current transaction-level approval can establish. In one designed 60-order fixture, selective recovery with current approval checks dispatched 56 legitimate orders by the final pickup, versus 12 under a full hold, with no detected unauthorized shipments in either arm. This is not a general safety guarantee or real-world savings measurement. The refund study also found that more elaborate version-scoped recovery did not outperform a strong conventional baseline.

## Cite the working paper

Stojanovski, Vlad. 2026. *Beyond the Kill Switch: Which Work Can Restart? — Simulating AI agent recovery while a transaction is unresolved.* Independent working paper v0.2, December 15, 2026. Agent Recovery Lab. https://github.com/vladprosper/agent-recovery-lab/blob/main/paper/Beyond_the_Kill_Switch_Working_Paper_v0.2.pdf.

For precise reproduction, use the [frozen evidence commit](https://github.com/vladprosper/agent-recovery-lab/tree/09a6fb2f9e435e459011bdfbd7deeb120a6d6c3a); paper version and experiment versions are separate. Use the commit-specific paper permalink when citing an archived revision. No DOI has been assigned.

## Version record

| Paper version | Date | Status |
|---|---|---|
| v0.2 | 2026-12-15 | First public working draft; independent critical review remains open. |

The original v0.1 was a private review draft, not an earlier public release. Future revisions should be added under new versioned file names and documented here rather than overwriting this PDF. No new experiments were run to prepare this public copy; release-status wording, copyright notice and pagination were adjusted.

PDF SHA-256: `25aa2f0fb75d75b109a44f09cbab089dc1382f6897a01b89b4b5210551f6f0c0`

## Reuse

Copyright © 2026 Vlad Stojanovski. The manuscript and figures are not MIT-licensed. The original Python simulation, test and tooling code is MIT-licensed within the scope described in [LICENSE](../LICENSE). Follow the citation and evidence links; see [limitations](../docs/limitations.md) and [reproduction](../docs/reproduction.md).
