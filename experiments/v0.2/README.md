# v0.2 research implementation

Unchanged executable simulation and test sources from original archived study. This newly written repository-facing README is not the original archive README. Start with [design](../../docs/experimental-design.md), [reproduction](../../docs/reproduction.md), [results](../../evidence/v0.2/RESULTS.md), and [limitations](../../docs/limitations.md). Do not edit frozen sources silently. New work uses separate outputs and explicitly versioned modifications.

## Scope and artifacts

The reviewed source implements P1 global suspension, P2 strong conventional recovery, P3 restricted work, P4-A scoped dependency-aware recovery and P4-B diagnostic. See policies.py for exact classes/conditions. 16 fault families and three dependency densities, 204 histories. The main results and replay match; P4-A did not exceed P2. Archived test results, frozen fixture manifest and full per-history summary are in evidence/v0.2. The original full evaluation guard additionally requires archived docs and exact interpreter; use the preserved ZIP for that run. Run local tests from this directory via python -m unittest discover -s tests -v. The repo's original source identity is verified in tools/reproduce.py.
