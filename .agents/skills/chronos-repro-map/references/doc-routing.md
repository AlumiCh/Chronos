# Chronos Doc Routing Reference

## Inputs

- User request about Chronos reproduction plans, current status, document truth, editable paths, or upstream/local boundaries.
- Current files in the repo, not prior chat memory.

## Required Read Order

1. `CURRENT_DECISIONS.md`: current mainline and non-goals.
2. `phase_plan.md`: task state and completion markers.
3. `REPO_MAP.md`: document status registry and read/write boundary.

Read `README.md` and `RMBench/README.md` only as upstream references, not as local progress logs.

## Process

- Separate current facts from design assumptions.
- If a request changes current phase status, update `phase_plan.md` only after evidence exists.
- If a request changes local workflow, prefer files under `repro/chronos_rmb/`.
- If a request implies editing official code or configs, surface that boundary before editing.

## Outputs

- State which files were used as current fact sources.
- Mark unverified claims as assumptions.
- Keep temporary phase observations out of long-lived truth docs unless they are accepted decisions.

## Collaboration With mattpocock Skills

- Use the domain-modeling and grill-with-docs ideas only for shared vocabulary and decision clarity.
- Do not create generic `CONTEXT.md`, ADR folders, or issue-tracker setup unless the user explicitly asks.
- This project already uses `CURRENT_DECISIONS.md`, `phase_plan.md`, and `REPO_MAP.md` as its governance surface.
