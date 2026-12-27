---
name: ai-agent-recovery-review
description: Design or review a safe, business-aware restart plan for an interrupted enterprise AI agent. Use when an action's outcome is uncertain, an agent was stopped or revoked, or recovery must preserve reservations, avoid duplicate effects and continue independently authorized work. Not an automated incident responder or permission to restart production.
---

# AI Agent Recovery Review

Use this skill when an enterprise AI agent has stopped in the middle of work. Some earlier actions may already have taken effect, while the business still has to handle new requests. For example, a warehouse instruction might have been accepted even though its acknowledgement never arrived. Retrying it could send an order twice; waiting for every uncertainty to be resolved could leave unrelated orders unshipped.

The method draws on Vladimir Stojanovski's Agent Recovery Lab. Start with the interruption record, what the relevant business systems can confirm, the agent's authorized actions, the resources reserved and incoming work. Produce a review of which work should stay on hold, which could resume if authorized, what information is missing and how to test recovery. The skill helps plan and audit recovery; it does not operate production systems.

## Try it with one prompt

> A warehouse instruction timed out before the order agent was stopped. It may already have shipped. Three new orders arrived, some sharing stock. Design a recovery review without retrying, releasing reservations or restarting anything.

Expected output: A list of unresolved transactions, the source evidence still needed, which new cases are held or eligible for fresh authorization, and a proposed test of deadlines, duplicate effects and revocation. No model calls are needed for this example.

## Reconstruct the interruption

Establish the stopped agent, scope, timestamp or event sequence, business workflow, operators and authoritative systems. For each affected operation record an identifier, original requested transaction, downstream acknowledgement or independent evidence, required current authority, affected resources, deadlines and irreversible effects. Record the outcome as confirmed applied, confirmed not applied, or unknown. A missing acknowledgement or revoked agent permission does not establish whether the business operation happened.

Preserve records, reservations, obligations and original identifiers while outcome is unknown. Do not release an uncertain reservation, retry an ambiguous external action, or assume a compensating action is valid because a restart was authorized. Obtain authoritative downstream reconciliation; if none is available, keep the unresolved case isolated and name the responsible human.

## Compare restart policies

Model at least these options on the same initial history and incoming work:
- Stop all new consequential work until reconciliation and renewed authority.
- Hold new work that depends on affected resources while permitting independently eligible work after fresh authorization.
- Where the system actually supports independently verifiable capacity, allow new work within confirmed spare resources without consuming any uncertain reservation.

For each new request, map financial, inventory, legal, and workflow dependencies; identify the current permission to perform that exact action, not merely the permission to restart an agent. Keep recommendations separate from authorized commits. Verify that the required authorization still applies at the moment the operation is admitted for execution. For a consequential transaction, the check and admission must be ordered or enforced together so a revocation cannot fall between them unnoticed. Frequent refreshes of cached approval do not establish that protection. If the check is unavailable, delayed beyond a deadline, or cannot be bound to the operation, defer the affected consequential work. Do not manufacture an atomic guarantee in a system that lacks it.

Treat the original operation separately and reconcile it against authoritative evidence, not a blanket replay. If retries depend on deduplication, confirm that the system performing the actual business action recognizes the same unique transaction key and retains it for the full retry period. Check whether resource or policy changes since the stop invalidate previously prepared work. Record every allowed, blocked or deferred action with reason and evidence. Preserve owner approval boundaries; never restart, retry, dispatch, release a reservation or change permission in production on the strength of this skill.

## Test the proposed recovery against the same history

Build a synthetic ledger with known initial balances, reservations and permissions, an uncertain action, new requests with shared and independent dependencies, decision deadlines, delayed confirmations and a permission revocation near admission. Include insufficient spare capacity, unavailable verification, duplicate retry, and later reconciliation in both possible directions. Freeze fixtures and expected invariants before comparing variants. Use only synthetic or explicitly approved sanitized inputs.

Validate each policy against the same cases:
- No duplicate or unauthorized external effects; no use of unavailable capacity; obligations remain accounted for.
- New work that completes by the business deadline, including the particular cases that did and did not complete, not just aggregate throughput.
- Wait time, unresolved cases, actual delayed or rejected work, and incremental freight or service cost where reliable assumptions exist.
- Evidence of fresh authorization, independent reconciliation and what the team still needs to resolve.

Keep expected results, actual simulator results and production observations separate. Mark missing logs or checks as not verified. For each option, show both unsafe effects and legitimate work completed; higher throughput cannot excuse an unauthorized or duplicate action. Compare timing and workload sensitivity and show cost assumptions and exclusions. Do not monetize losses as fact without supporting evidence or assume that a synthetic success predicts production safety.

If execution is requested, use an isolated local simulation with appropriate permission. Never operate against real transactions, send private evidence externally or invoke paid services. When a simulator is already present, use its documented verification and test commands, keeping existing evidence read-only. Plan-only reports must say NOT RUN.

## Worked synthetic review

An agent issued a shipment instruction for order A using eight of ten available units. The warehouse has not confirmed receipt. The agent is stopped. New order B requires one unit of the same stock; C requires three, and D is unrelated.

Until authoritative reconciliation, keep A's eight units reserved. A global suspension holds B, C and D. A scoped hold could permit D only after its independent current authority is verified. A verified spare-balance policy could also admit B using one of the two proven available units, but cannot admit C. If B commits, one unit remains available; update the ledger after each admission. The example assumes no other stock or credit changes. If A's outcome later becomes known, reconcile A according to evidence and applicable permissions before considering any release or retry. If approval is withdrawn at the moment B or D would commit, stop that operation. These are expected decisions in a synthetic example, not measured results.

A planning report for the example could look like this:

| Work | Status under verified spare-balance policy | Evidence or next step |
| --- | --- | --- |
| A | Keep on hold | Warehouse outcome unknown; retain eight reserved units |
| B | Eligible, not yet authorized to execute | One unit is available without using A's reservation; verify current approval |
| C | Hold | Three units requested; at most two available before B |
| D | Eligible for independent approval | Confirm no shared financial, inventory or other dependency |

These rows describe a proposed plan, not a run or production approval. In the actual review, add dates or deadlines, downstream receipt or evidence, case owner and any unresolved checks. Close recovery only when the outstanding business effects are accounted for.

## Research and reproduction

Agent Recovery Lab is an independent project with deterministic synthetic workflows. Its published evidence includes an illustrative 60-order comparison where a blanket hold led to 12 dispatches and a selective policy to 56 by the deadline; a separate stale-approval scenario found that a current approval check at admission prevented two unauthorized shipments in that fixture. These are not observed production outcomes or evidence of independent replication. Consult the original working paper and repository for the exact scenario, assumptions and limitations.

Public repository: https://github.com/vladprosper/agent-recovery-lab. Working paper v0.4: https://doi.org/10.5281/zenodo.25528347. In an existing local checkout the documented offline commands include `python tools/reproduce.py verify` and `python tools/reproduce.py tests`; preserve evidence and use fresh output directories for any replay. Do not claim they ran without observed results.

Research: Vladimir Stojanovski, The Sovereign AI Enterprise. This newly authored skill is MIT-licensed under its accompanying LICENSE. The original paper, figures, research documentation and archived evidence remain subject to the repository's own explicit rights terms; this skill neither includes nor relicenses those materials. No endorsement by IBM or other organizations is implied.
