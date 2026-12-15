# Glossary

| Term | Meaning here |
| --- | --- |
| Agent containment | Stopping new work; modeled by scripted permission/containment, not guaranteed isolation in a distributed system. |
| Original obligation / R0 | Earlier transaction admitted before stop whose downstream outcome is uncertain. |
| Terminal evidence | Authoritative modeled confirmation of prior completed/absent action, not a timeout. |
| Reservation | Credit and stock accounted for conservatively while original remains unresolved. |
| Global suspension | Hold all new releases until original terminal evidence and full permission. |
| Restricted precheck | Preparatory checks allowed, but releases wait for full permission. |
| Selective recovery | Scoped grant enables individually eligible new releases while original hold remains. |
| Grant | Modeled owner's permission to operate; separate from business approval. |
| Authoritative source match | Modeled current business approval comparison at admission. Does not independently grant approval. |
| Serialized admission | Source comparison and admission occur within ordered logical loop; not actual distributed atomicity. |
| Legitimate release | An admission not marked invalid by replay; not dispatched or delivered necessarily. |
| Regular / expedited | Modeled carrier handoff routes with different cutoffs and assumed premium costs. |
| Unfinished case-ticks | Sum of unresolved offered work through logical time in refund extension; not necessarily costly/avoidable. |
| Scenario / fixture | Designed workload and fault configuration. |
| Arm / configuration | Competing recovery policy/verification condition for a shared fixture. |
| History | Complete execution of one fixture and configuration, including event journal and metrics. |
| Repeat | Same-source deterministic re-execution; not independent empirical replication. |
| Mutation test | Deliberately altered event/control checking that evaluator detects certain errors. |
| Modeled cost | Post-processing of synthetic outcomes and declared hypothetical weights; not realized savings or ROI. |
