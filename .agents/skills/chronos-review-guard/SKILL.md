---
name: chronos-review-guard
description: "Use automatically when reviewing Chronos/RMBench repo changes, checking git diff, commit readiness, phase_plan.md updates, REPO_MAP.md doc_status, CURRENT_DECISIONS.md consistency, .agents/skills changes, repro/chronos_rmb overlays, read-only RMBench boundaries, or whether data/checkpoints/logs leaked into Git. Do not use for generic algorithm explanation, long training execution, or replacing a full external PR review."
---

# Chronos Review Guard

Use this skill to review local changes against the Chronos reproduction contract.

Before reviewing, read:

1. `CURRENT_DECISIONS.md`
2. `phase_plan.md`
3. `REPO_MAP.md`

Then apply `references/review-checklist.md` to check scope, evidence, read-only boundaries, generated artifacts, and phase-plan consistency.

Findings should lead, ordered by severity, with file paths and line references where useful.
