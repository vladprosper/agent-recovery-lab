# AI Agent Recovery Review

Use when an agent has stopped and important business actions may be unresolved. The objective is to preserve the uncertain obligations and identify which new work could safely proceed. This free skill turns the research into instructions a compatible AI agent can use. It is available independently of the original experiment and needs no model API, paid integration or live access for planning or reviewing supplied replies.

## Install

With an existing compatible agent and the Skills CLI (Node.js and network access are needed for the install):

```sh
npx skills add vladprosper/agent-recovery-lab --skill ai-agent-recovery-review
```

Or copy the [skill directory](./ai-agent-recovery-review/) into the agent's skill folder. Read its [SKILL.md](./ai-agent-recovery-review/SKILL.md) before use. The skill does not run the original lab automatically.

## Try it with a short prompt

> A warehouse instruction timed out before the order agent was stopped. It may already have shipped. Three new orders arrived, some sharing stock. Design a recovery review without retrying, releasing reservations or restarting anything.

Expected output: A list of unresolved transactions, the source evidence still needed, which new cases are held or eligible for fresh authorization, and a proposed test of deadlines, duplicate effects and revocation.

## Where this fits

- [Business AI Acceptance Benchmark](https://github.com/vladprosper/local-ai-benchmark/tree/main/skills/business-ai-acceptance-benchmark): select a model for an actual job.
- [AI Model Upgrade Review](https://github.com/vladprosper/ai-upgrade-lab/tree/main/skills/ai-model-upgrade-review): compare a current model and a proposed replacement.
- [AI Agent Recovery Review](https://github.com/vladprosper/agent-recovery-lab/tree/main/skills/ai-agent-recovery-review): plan recovery after an interruption or revoked authorization.

The experiments are separately documented at the root of each repository. Their findings come from specific synthetic workloads and are not production acceptance criteria. The skill and its examples are independent guidance; using them does not establish that a model or workflow is safe.

The new skill is MIT-licensed under its own [LICENSE](./ai-agent-recovery-review/LICENSE). The original working paper, figures, research documentation and archived evidence retain their existing rights. This license applies only to the newly authored skill; no original asset or archive was changed.
