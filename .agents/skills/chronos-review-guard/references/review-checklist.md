# Chronos Review Guard Reference

## Inputs

- User request for review, diff check, commit readiness, or repo hygiene.
- Current governance files and the actual Git state.

## Required Checks

1. Scope: changes should support the current Chronos/RMBench reproduction mainline unless the user asked otherwise.
2. Source of truth: phase status must match `phase_plan.md`; current decisions must match `CURRENT_DECISIONS.md`.
3. Read-only boundary: flag unexpected edits under `README.md`, `RMBench/policy/Chronos/**`, `RMBench/script/**`, `RMBench/task_config/**`, or `RMBench/envs/**`.
4. Overlay boundary: local configs, wrappers, reports, and generated smoke outputs should live under `repro/chronos_rmb/`.
5. Generated artifacts: data, assets, checkpoints, logs, eval outputs, and large binaries should be ignored or untracked outside commit scope.
6. Documentation status: new durable docs should use or respect `doc_status`, `truth_role`, `writable`, `last_verified`, and `notes` when they belong in the repo map.
7. Claims: separate run-verified, static-checked, and not-yet-verified facts.

## Outputs

- Findings first, ordered by severity.
- Include exact paths and commands used for verification.
- If no issues are found, state residual risks and unverified areas.

## Collaboration With mattpocock Skills

- Borrow the code-review split between Standards and Spec.
- In this repo, Standards means the read-only boundary, overlay discipline, ignore hygiene, and concise project docs.
- Spec means the user's requested Chronos reproduction task and the current `phase_plan.md`/`CURRENT_DECISIONS.md` contract.
