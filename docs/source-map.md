# Source implementation map

## Refund baseline (v0.2 and copied baseline in v0.2.1)

| Module | Responsibility |
| --- | --- |
| recovery_lab/models.py | Immutable cases, observations, permissions and decisions. |
| fixtures.py | Seeded case mix, fault families and calibration inputs. |
| scheduler.py | Deterministic logical ordering and journal. |
| workflow.py | Owner authority, original hold, evidence projection, pending work, resources and results. |
| provider.py | Admitted attempts and synthetic ledger; idempotence/payload checks. |
| policies.py | Strong conventional and other recovery policy choices. |
| boundary.py | Admission checks against observable state, not hidden truth. |
| evaluator.py | Separate event/ledger replay: actual effects, authority, resources and progress. |
| integrity.py | Check fixture events are delivered. |
| __main__.py | Calibration/pilot/freeze/evaluation/compare CLI. |
| tests/test_lab.py | Source and evaluator regression tests. |

v0.2.1 adds extension.py (short-grant and synthetic authoritative verification modes), run_extension.py (matched run), complete_extension.py (documented historical continuation of incomplete matrix), audit_extension.py (audit logged source matches; needs full original histories), baseline_backlog.py (baseline waiting calculation using original journals), economics.py and assumptions.json (post-processing), tests/test_extension.py (extension tests). The archived source files remain unchanged; new repo tooling lives in tools/.

## Fulfillment (v0.3)

fulfillment.py: FAMILIES/ARMS/LOADS and logical business clock; fixture builds synthetic orders and constraints; simulate emits journals with holds, grants, verification, queue, pack and dispatch; evaluate separately replays against fixture truth; run writes per-history JSONL and per-arm summary. economics.py processes summary to compare premium transport assumptions. test_fulfillment.py includes control and mutation tests. protocol.md freezes declared design. freeze.sha256 verifies three named source/protocol files, not validation of claims.

## Repository documentation and derived tools

The README and docs explain use, terms, context and claim limitations. tools/reproduce.py verifies payload/source, runs tests and reproducible v0.3 output, and stages v0.2.1 inputs. tools/inspect_results.py selects observed results and trace events. tools/figures.py renders derived SVG and cost assumptions; figures are not new measured outputs. evidence is read-only by convention; separate original versus derived artifacts are labeled. Never silently update a historical artifact.
