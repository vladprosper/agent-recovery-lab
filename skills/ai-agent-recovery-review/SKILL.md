---
name: ai-agent-recovery-review
description: Design or review a safe, business-aware restart plan for an interrupted enterprise AI agent. Use when an action's outcome is uncertain, an agent was stopped or revoked, or recovery must preserve reservations, avoid duplicate effects and continue independently authorized work. Not an automated incident responder or permission to restart production.
---

# AI Agent Recovery Review

An agent can be stopped while its earlier actions remain unresolved. A restart decision needs to account for the business state and the authority to act, not just whether the software can run again. This independent review procedure is inspired by Vladimir Stojanovski's Agent Recovery Lab. It is a planning and audit aid, not an execution controller.

## Reconstruct the interruption

Establish the stopped agent, scope, timestamp or event sequence, business workflow, operators and authoritative systems. For each affected operation record an identifier, original requested transaction, downstream acknowledgement or independent evidence, required current authority, affected resources, deadlines and irreversible effects. Categorize its outcome as confirmed applied, confirmed not applied, or unknown. A timeout, missing response or revoked agent permission is not proof that an effect did not occur.

Preserve records, reservations, obligations and original identifiers while outcome is unknown. Do not release an uncertain reservation, retry an ambiguous external action, or assume a compensating action is valid because a restart was authorized. Obtain authoritative downstream reconciliation; if none is available, keep the unresolved case isolated and name the responsible human.

## Compare restart policies

Model at least these options on the same initial history and incoming work:
- Stop all new consequential work until reconciliation and renewed authority.
- Hold new work that depends on affected resources while permitting independently eligible work after fresh authorization.
- Where the system actually supports independently verifiable capacity, allow new work within confirmed spare resources without consuming any uncertain reservation.

For each new request, map financial, inventory, legal, and workflow dependencies; identify the current permission to perform that exact action, not merely the permission to restart an agent. Keep recommendations separate from authorized commits. Recheck applicable approval and revocation immediately at the admission boundary, serialized or atomically enforced with the consequential operation where feasible. A stale cached entitlement, frequent refresh, or eventual audit is not a substitute for that guarantee. If the check is unavailable, delayed beyond a deadline, or cannot be bound to the operation, defer the affected consequential work. Do not manufacture an atomic guarantee in a system that lacks it.

Treat the original operation separately and reconcile it against authoritative evidence, not a blanket replay. Where deduplication is relied on, validate it at the effect-owning system for the original idempotency identity and retention period. Check whether resource or policy changes since the stop invalidate previously prepared work. Record every allowed, blocked or deferred action with reason and evidence. Preserve owner approval boundaries; never restart, retry, dispatch, release a reservation or change permission in production on the strength of this skill.

## Test the proposed recovery

Build a synthetic ledger with known initial balances, reservations and permissions, an uncertain action, new requests with shared and independent dependencies, decision deadlines, delayed confirmations and a permission revocation near admission. Include insufficient spare capacity, unavailable verification, duplicate retry, and later reconciliation in both possible directions. Freeze fixtures and expected invariants before comparing variants. Use only synthetic or explicitly approved sanitized inputs.

Validate each policy against the same cases:
- No duplicate or unauthorized external effects; no use of unavailable capacity; obligations remain accounted for.
- New work that completes by the business deadline, including the particular cases that did and did not complete, not just aggregate throughput.
- Wait time, unresolved cases, actual delayed or rejected work, and incremental freight or service cost where reliable assumptions exist.
- Evidence of fresh authorization, independent reconciliation and what the team still needs to resolve.

Distinguish expected, simulated and observed behavior; report missing logs or checks as not verified. Record safety and availability separately; higher throughput cannot excuse a violation. Compare timing and workload sensitivity and show cost assumptions and exclusions. Do not monetize losses as fact without supporting evidence or assume that a synthetic success predicts production safety.

If execution is requested, use an isolated local simulation with appropriate permission. Never operate against real transactions, send private evidence externally or invoke paid services. When a simulator is already present, use its documented verification and test commands, keeping existing evidence read-only. Plan-only reports must say NOT RUN.

## Worked synthetic review

An agent issued a shipment instruction for order A using eight of ten available units. The warehouse has not confirmed receipt. The agent is stopped. New order B requires one unit of the same stock; C requires three, and D is unrelated.

Until authoritative reconciliation, keep A's eight units reserved. A global suspension holds B, C and D. A scoped hold could permit D only after its independent current authority is verified. A verified spare-balance policy could also admit B using one of the two proven available units, but cannot admit C. If A's outcome later becomes known, reconcile A according to evidence and applicable permissions before considering any release or retry. If approval is withdrawn at the moment B or D would commit, stop that operation. These are expected decisions in a synthetic example, not measured results.

The reviewer should explain what information permits each admission, what is still unknown, which affected items must be reconciled, and which counts change under a missed deadline. A technically successful restart cannot close the business incident until the outstanding effects are accounted for.

## Research and reproduction

Agent Recovery Lab is an independent project with deterministic synthetic workflows. Its published evidence includes an illustrative 60-order comparison where a blanket hold delivered 12 and a selective policy delivered 56 by the deadline; a separate stale-approval scenario examined admission checks. These are not observed production outcomes or evidence of independent replication. Consult the original working paper and repository for the exact scenario, assumptions and limitations.

Public repository: https://github.com/vladprosper/agent-recovery-lab. Working paper v0.4: https://doi.org/10.5281/zenodo.25528347. In an existing local checkout the documented offline commands include `python tools/reproduce.py verify` and `python tools/reproduce.py tests`; preserve evidence and use fresh output directories for any replay. Do not claim they ran without observed results.

Research: Vladimir Stojanovski, The Sovereign AI Enterprise. This newly authored skill is MIT-licensed under its accompanying LICENSE. The original paper, figures, research documentation and archived evidence remain subject to the repository's own explicit rights terms; this skill neither includes nor relicenses those materials. No endorsement by IBM or other organizations is implied.
