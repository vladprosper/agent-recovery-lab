# v0.3 research implementation

Unchanged executable simulation and test sources from original archived study. This newly written repository-facing README is not the original archive README. Start with [design](../../docs/experimental-design.md), [reproduction](../../docs/reproduction.md), [results](../../evidence/v0.3/RESULTS.md), and [limitations](../../docs/limitations.md). Do not edit frozen sources silently. New work uses separate outputs and explicitly versioned modifications.

## Scope and artifacts

Independent fulfillment simulator. Start with protocol.md (declared matrix), fulfillment.py (generator, simulation, evaluator, runner), test_fulfillment.py (19 checks) and economics.py (freight post-processing). Full original 144 primary histories and matching summary in evidence/v0.3. From repo root python tools/reproduce.py fulfillment --out local-runs/new-run generates and checks both archived files. Simulated t=0 9:00, t=300 14:00; release cutoff t=180, regular carrier t=240. R0 is excluded from offered new orders. Main figure uses late_reconciliation, load 60. Separate stale_approval fixture shows shorter grant lifetime does not refresh business authority.
