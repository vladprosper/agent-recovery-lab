# Reproduction guide

Use isolated local checkout, Python 3.11+ standard library. No server, credentials, live orders, provider or paid API. Run from repo root; evidence is read-only by convention. For a quick inspection and test, run these three commands first:

    python3 tools/reproduce.py verify
    python3 tools/inspect_results.py
    python3 tools/reproduce.py tests

Inspection reads the saved v0.3 late-reconciliation 60-order fixture and requires no simulation run. The [v0.4 results](../evidence/v0.4/RESULTS.md) and [standard comparison data](../evidence/v0.4/standard.csv) provide the three-policy comparison directly.

For deterministic reproduction of the archived v0.3 and v0.4 outputs, use fresh output directories:

    python3 tools/reproduce.py fulfillment --out local-runs/fulfillment-replay
    python3 tools/reproduce.py supplement --out local-runs/check-v04
    python3 tools/figures.py --out local-runs/figures

Verify checks the included file inventory using the v0.4 manifest when present, then the earlier public package manifest (otherwise the historical assembly manifest), source identity and reconstructed historical bytes. The frozen research snapshot and its original manifest remain unchanged at commit 09a6fb2f9e435e459011bdfbd7deeb120a6d6c3a. Tests execute all four suites. Fulfillment runs original v0.3 source and compares summary.csv and concatenated histories byte-for-byte. Assembly Python 3.12.16; archived main Python 3.13.5. If results differ preserve both outputs, report deviation; never change expected hashes.

## v0.2 original full freeze

204-history archive contains strict source/interpreter guard including archived documentation. Original archive includes exact frozen manifest, README/REVIEW and archived full summary. Obtain preserved ZIP from research archive, verify SHA-256 (archive-provenance.json), extract privately. Manifest records exact Python 3.13.5 build string; strict execution rejects different source or interpreter. From extracted root:

    python -m unittest discover -s tests -v
    python -m recovery_lab evaluate --manifest fixtures/frozen.json --out runs/new_replay
    python -m recovery_lab compare --left runs/main_01 --right runs/new_replay

Do not rerun freeze/change manifest to evade checks. Repository core code/tests can run and inspect original metrics; optional new pilot/calibration is a distinct diagnostic, not archived full evaluation. Strict full matrix not rerun in assembly.

## v0.2.1 verification extension

For new synthetic diagnostic subset on checked-in code, prepare exact inputs from compressed evidence into fresh staging directory:

    python tools/reproduce.py extension-inputs --out local-runs/extension-source
    cd local-runs/extension-source
    python -m unittest discover -s tests -v
    python run_extension.py --out new_subset --subset
    python economics.py --assumptions assumptions.json --out new_economics.csv

Full run uses run_extension.py --out new_full_run (480 histories) and can be time-consuming. Runner asserts cached rows equal original baseline metrics; differences stop execution. New run with replacement documentation is diagnostic, not identical full archive hash. Historical audit_extension.py expects original main/continuation/replay histories; run against complete privately retained ZIP, not compact repo. At assembly original audit passed 480 completed histories, 50 exact repeats, 288 fenced histories with 7,142 linked new financial admissions.

## Targeted inspection

    python tools/reproduce.py supplement --out local-runs/check-v04
    python tools/inspect_results.py --family stale_approval --load 60

Generated charts derive from archived CSVs, not manual transcription or a new experiment.


## Warehouse supplement and figures
The supplement command requires Python with lzma support. It checks the archived 144 outcomes, replays 36 overlapping treatment histories and verifies all five generated CSVs plus the 540 uncompressed journal records. Keep assertions enabled. See [the inspection guide](supplement-v0.4.md). For optional graphics, use NumPy and Matplotlib (tested with 2.3.5 and 3.10.8). Simulation and verification need only the standard library.

    python tools/paper_figures_v04.py local-runs/paper-figures

This creates 13 PNGs and corresponding SVGs. Rendering depends on fonts and library versions. The two archived SVGs illustrate the new comparisons. The original v0.2 public and assembly manifests describe their own pinned commits. The v0.4 inventory covers the listed research-package files, not later portable skill files. Historical manifests stay pinned to their original commits.
