# What can the warehouse release while one instruction is still unresolved?

A replacement-parts distributor has reserved two units and $25,000 of a buyer’s credit. The warehouse has not confirmed whether it accepted the instruction. Both selective policies keep those reservations intact. Their disagreement is about other orders. Should the distributor hold every order sharing the account or stock item, or let new orders use whatever remains?

Read the [results](../../evidence/v0.4/RESULTS.md) for the answer, the [protocol](protocol.md) for the comparisons and the [evidence map](../../docs/supplement-v0.4.md) for a worked example. This is a follow-up to the original warehouse study. The baseline and two scheduling comparisons were explored during review. The full matrix and sensitivity plan were written down locally before running this implementation. They were not preregistered.

## Reproduce the package
Use an isolated checkout with standard Python 3.11 or later, including lzma support. Work from the repository root. Choose a new output path each time. No credentials or external services are used. Keep assertions enabled.

    python tools/reproduce.py verify
    python experiments/v0.4/test_supplement.py -v
    python tools/reproduce.py supplement --out local-runs/check-v04

The last command writes five CSVs, compressed journals and an uncompressed journal digest. It checks every generated CSV byte and all decompressed JSON Lines bytes against the published supplement. Verify the original warehouse outcomes separately with the [reproduction guide](../../docs/reproduction.md). To regenerate charts, follow the optional rendering instructions there.

## How the code fits together

- [warehouse.py](warehouse.py) defines one comparison at a time and a small, separately written immediate-approval simulator. It takes the original orders from the archive. All three policies receive the same fixture. The only new policy is isolate.
- [audit.py](audit.py) reconstructs evidence against fixture truth and the specified treatment. It checks offers, initial reservations, late commits, terminal evidence, grant timing, retry probes, capacity, match linkage, approval, payloads, balances, packing sequence, cutoff times, routes and express capacity. Invalid release and dispatch IDs are separate. A malformed journal stops scoring. The evaluator does not prove that every possible request was attempted, that a policy was optimal or that other execution paths are contained.
- [run.py](run.py) verifies input fingerprints, replays the original engine, applies the additional checks to all 144 records and reconciles key outcomes. It requires exact event parity in all 36 overlapping original global and immediate arms. Outputs identify each input, intervention and result.
- [test_supplement.py](test_supplement.py) exercises the new comparison, order permutations and mutated journals. It checks that a missing packing completion cannot invalidate a correct earlier release. The original 19 warehouse tests still belong to v0.3.

The two code paths share the same assumptions and authoring context. Their agreement supports a reproducibility claim within this model. It supplies no production safety guarantee. All original sources, evidence and manifests remain available at the [baseline commit](https://github.com/vladprosper/agent-recovery-lab/tree/64f091854e71c7aee6d4183c72323ca88a08ae8b).
