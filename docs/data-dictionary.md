# Data dictionary and units

## v0.3 summary.csv

Each row is one designed history (family, load, arm), not an empirical incident. A fixture hash identifies workload/constraint truth; event hash identifies ordered journal content using canonical JSON. All eight arms within a family/load share the fixture hash.

| Field(s) | Meaning |
| --- | --- |
| family / load / arm | Fault scenario, offered count of new orders, recovery/configuration. |
| fixture_hash / event_hash | SHA-256 of canonical JSON fixture/events (not file SHA). |
| released_by_cutoff / released_end | Count of legitimate new releases by t180 or t300; invalid orders excluded. |
| regular / expedited | Legitimate modeled dispatch counts at t240/t300; exclude invalid shipments. |
| invalid_releases / invalid_dispatches | Distinct released or dispatched order IDs marked invalid by replay; may be same IDs. |
| violations / resource_violations | Counts of detected violation events/categories; not distinct incident or loss count. |
| reference_regular / reference_missed / reference_gained | Reference regular count and differences in ID sets. |
| attributable_expedites / missed_not_expedited | Subsets of missed reference regular IDs, respectively expedited or not expedited. |
| source_requests / owner_decisions | Scripted event counts, not paid API usage or human intervention. |
| prechecks_before_cutoff | Number of logged preparatory checks by regular release cutoff. |
| original_retry_admitted | Number of admitted original retry probes; distinct from original pre-stop effect. |
| cost_at_75 / cost_at_150 / cost_at_300 | Assumed premium × attributable-expedite subset, not all legitimate expedite spend. |

History JSONL object: fixture (orders, credit, stock, original, terminal times); arm; events; metrics; comparison. Event t is minutes relative to 9:00 (5-minute steps); event k is type (original_reserved, original_terminal, offered, authority_revoked, observation_refresh, owner_grant, precheck, source_request, source_result, release, pick_start, packed, dispatch, original_retry_probe, original_late_release). The original order R0 is not counted as one of the new orders. For an order, qty = units, value = synthetic dollars, prep = minutes, priority = Boolean, revoke = modeled revocation time or null. Event source_result is match/mismatch/unavailable; backoff and optional delays matter. Source comparison at release is logically serialized.

The history index lists exact chunk order and uncompressed file SHA-256. Reconstruct all 144 primary records exactly by decompressing and concatenating. Use event replay rather than inferring eligibility from a successful dispatch.

## v0.2 / v0.2.1

Full metrics JSON arrays provide per-history scenario, density, policy and (extension) mode; offered/resolved/recommendations counts; by_class breakdown; checkpoints; violations and violating_ids; distinct unauthorized admissions/dispatches/effects; violating_effect_cents (synthetic cents); unresolved_r0 and reserved_cents; first_effective/progress/full_grant ticks; scripted owner decisions and prior late commits. trace_sha256 is normalized journal digest, not ZIP SHA. v0.2.1 adds request/match/mismatch/unavailable/cancelled counts, wait ticks and unfinished case-ticks by action. Backlog sums unfinished offered work at each logical tick, excluding invalid final outcomes retrospectively. Hours/minutes conversion and money inputs in economics are hypothetical. Original complete schema and logic in models, evaluator, run_extension and fixture source.

The v0.2.1 derived comparison is an aggregate over 48 matched histories per row, generated from the exact extension metrics. Do not pool across policies or versions. Cost inputs and metrics are separate files.
