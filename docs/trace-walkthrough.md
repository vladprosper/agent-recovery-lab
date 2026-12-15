# Walk through the two key event histories

## Late reconciliation, 60 orders

Read evidence/v0.3/summary.csv, select family late_reconciliation, load 60 and arms global/immediate. The history index points to the one corresponding compressed JSONL chunk (eight arms). Compare same fixture_hash, then inspect ordered events. Global will show original_reserved at t0, terminal evidence at t210 (12:30), full owner_grant at t215, release events after the regular cutoff t180, and expedited dispatch at t300. Immediate shows scoped grant after t30, prechecks, source_result=match before release, pick_start, packed and regular dispatch at t240. Keep original reservation separate from new orders. The original does not need to be retried to resume unrelated eligible work.

Check both legitimate dispatch and invalid_dispatch counts; zero detected unauthorized shipments does not prove no other risks. Report 56 vs 12 and full route split (47+9 vs 0+12). A separate outage configuration eventually releases all 60 but dispatches 29, demonstrating need to evaluate business outcomes, not just releases.

## Stale approval, separate 60-order fixture

Run:

    python tools/inspect_results.py --family stale_approval --load 60 --trace

Examine O002/O003: revoked at t50; arrive t60/t65; cached/short release t70/t75; warehouse dispatch t240. Current compare blocks mismatches. Compare grant counts and approval state independently. The same two synthetic orders reappear across alternative histories; do not sum them as four independent unauthorized effects. $6,000 is the synthetic face value, not financial loss.

## Other useful checks

- Early reconciliation: compare restricted vs global; improved prechecks/releases do not necessarily improve dispatch because warehouse capacity constrains service.
- Unresolved original: cannot infer that R0 failed; global may finish with zero dispatch and no premium spend, which is not a desirable economic outcome alone.
- Tight resources: retain original exposure and required headroom even for new orders.
- Earlier refund F06 (unresolved) and F10 (late reconciliation) can illustrate conditional permitted progress; F12 no verified safe work and F16 no containment show that partial restart does not guarantee progress. F15 surfaces stale evidence. Compare P2 against P4-A, not only global P1.

Earlier trace samples are compressed under evidence; the full original journals remain in preserved archives. Replay against truth not solely the policy's apparent success.
