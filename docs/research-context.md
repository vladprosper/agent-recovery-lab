# Related-work starting points and research context

This is the original preliminary reading map, not the full related-work review. See section 2 and the references in the [working paper v0.2](../paper/Beyond_the_Kill_Switch_Working_Paper_v0.2.pdf) for the more complete comparison and contribution boundary. Independent review remains open.

| Source | Why examine it |
| --- | --- |
| García-Molina and Salem, Sagas (1987), https://www.cs.princeton.edu/research/techreps/598 | Long-running transactions, interleaving and compensating actions; established prior art. |
| Saltzer, Reed and Clark, End-to-End Arguments in System Design (1984), https://cyber.harvard.edu/openlaw/msdoj/endtoend.pdf | Duplicate suppression, acknowledgement and appropriate application-layer guarantees. |
| Pang et al., Zanzibar (2019), https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/ | Consistent authorization amid state changes; do not equate Zanzibar with our business approval mechanism. |
| Featonby, Making retries safe with idempotent APIs, https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ | Retry and ambiguous side-effect outcomes in practical systems. |
| NIST SP 800-61 Rev. 3 (2025), https://doi.org/10.6028/NIST.SP.800-61r3 | Incident response and recovery context. |
| NIST AI 600-1 (2024), https://doi.org/10.6028/NIST.AI.600-1 | Generative AI risk governance context. |
| Yao et al., tau-bench (2024), https://arxiv.org/abs/2406.12045 | Tool-agent-user evaluation and state-based success measures. |

The distinctive question to investigate is conditional business recovery with unresolved obligations, current approval, deadline-constrained progress and economic sensitivity. It is not enough to compare with weak global suspension alone. The v0.2 negative finding matters because strong conventional recovery already embodies several relevant controls. Additional literature review should include operational resilience, business continuity, distributed transaction semantics, current agent evaluations and adversarial safety. These sources are leads verified at discovery level, not full comparative literature review.
