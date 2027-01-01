# Beyond the Kill Switch: Which Work Can Restart?

**How to decide which orders can proceed after an AI agent stops**

Vladimir Stojanovski · Independent working paper v0.6 · Revised January 1, 2027 (first published December 15, 2026)

**[Read the current paper v0.6 (Zenodo, 44 pages)](https://doi.org/10.5281/zenodo.25863246)** · [Original v0.4 PDF](Beyond_the_Kill_Switch_Working_Paper_v0.4.pdf) · [Code and evidence](https://github.com/vladprosper/agent-recovery-lab/tree/90d3997239c56b0bf98531de9099358c01511e4f) · [Reproduction guide](../docs/reproduction.md)

A distributor stops an AI agent after a warehouse fails to confirm a $25,000 order. The distributor keeps the stock and credit reserved. Must the next 60 orders wait?

In one simulation, waiting for confirmation leaves time to ship 12 orders. Two rules for resuming work early each ship 56, but only 53 orders appear in both sets. One rule requires four more expedited shipments. At an assumed $150 extra per order, the difference is $600.

- **Sections 7.1–7.4** trace the shipping deadlines and show what changes when the warehouse never answers.
- **Sections 7.5–7.6** compare the two restart rules under different workloads and packing constraints.
- **Sections 8–9** explain the cost assumptions and the controls a real system would need.
- **Appendix A** connects the claims to the [original evidence](https://github.com/vladprosper/agent-recovery-lab/tree/09a6fb2f9e435e459011bdfbd7deeb120a6d6c3a) and [follow-up results](https://github.com/vladprosper/agent-recovery-lab/blob/90d3997239c56b0bf98531de9099358c01511e4f/evidence/v0.4/RESULTS.md).

This independent working paper has not been peer reviewed. The experiments use synthetic orders and scripted decisions. The findings do not establish production safety, actual savings or IBM endorsement.

## Suggested citation

Stojanovski, Vladimir. 2027. *Beyond the Kill Switch: Which Work Can Restart? How to decide which orders can proceed after an AI agent stops.* Independent working paper v0.6, January 1. Zenodo. [10.5281/zenodo.25863246](https://doi.org/10.5281/zenodo.25863246). Cite the original v0.4 as [10.5281/zenodo.25528347](https://doi.org/10.5281/zenodo.25528347).

## Public versions

| Paper | Date | Scope |
| --- | --- | --- |
| [v0.6 on Zenodo](https://doi.org/10.5281/zenodo.25863246) | January 1, 2027 | Current paper. Editorial and interpretive clarifications; no new experiments or evidence changes. |
| [v0.4 PDF](Beyond_the_Kill_Switch_Working_Paper_v0.4.pdf) | December 15, 2026 | Earlier public paper. Adds a comparison of two selective restart rules, additional checks of the event histories and tests of queue order, capacity and timing. |
| [v0.2 PDF](Beyond_the_Kill_Switch_Working_Paper_v0.2.pdf) | December 15, 2026 | First public working paper. Covers the refund studies and original warehouse simulation. |

Paper v0.3 was an intermediate review draft. The original warehouse experiment carries its own version number, v0.3. The v0.4 and v0.6 papers have distinct version DOIs; the experiment version remains v0.4.

### PDF checksums (SHA-256)

- v0.6 (Zenodo PDF) <code>86bdbc978d4cc790f4949abc2685aff5f065765b3c665179f0d0441b82553b92</code>
- v0.4 <code>371c8e6279edec68d9b7ed9548297830ba432c18cdcaa7af1d073fabb8c55da5</code>
- v0.2 <code>25aa2f0fb75d75b109a44f09cbab089dc1382f6897a01b89b4b5210551f6f0c0</code>

## Reuse

Copyright © 2026 Vlad Stojanovski. The author retains copyright in the paper, figures, research documentation and archived data. The MIT license applies to the original Python simulation, test and tooling code as described in [LICENSE](../LICENSE).
