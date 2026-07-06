# Chronos Data Smoke Reference

## Inputs

- `CHRONOS_REPO_ROOT`, `RMBENCH_ROOT`, `CHRONOS_REPRO_ROOT`, `CHRONOS_DATA_ROOT`, and `CHRONOS_OUTPUT_ROOT` when available.
- Official data references from `README.md`, `RMBench/README.md`, and read-only code.
- Actual filesystem state under `RMBench/data/`, `RMBench/assets/`, or an external `CHRONOS_DATA_ROOT`.

## Process

1. Confirm the current target task from `phase_plan.md`; do not assume Phase 2-4 are complete.
2. Locate `cover_blocks/demo_clean` data and record whether paths came from env vars, overlay config, or upstream defaults.
3. Inspect HDF5 file counts and top-level keys with a short read-only command.
4. For scaler work, prefer an overlay output path or a copied config under `repro/chronos_rmb/configs/`.
5. Record durable findings in `repro/chronos_rmb/data_manifest.md` or a phase report when requested.

## Boundaries

- Do not download large data unless the user explicitly asks in the current turn.
- Do not commit assets, HDF5 files, checkpoints, logs, or eval outputs.
- Do not edit `RMBench/policy/Chronos/M_dataset_robotwin3D_E.py` just to change paths; route paths through env vars or overlay wrappers.

## Outputs

- Report verified paths, counts, and HDF5 keys.
- Distinguish missing data from path misconfiguration.
- If blocked, name the exact missing path or env var.

## Collaboration With mattpocock Skills

- Borrow the research skill's primary-source rule when checking external data instructions: prefer upstream README, scripts, and code over blog posts.
- Borrow the diagnosing-bugs feedback-loop idea for dataset failures: create the smallest command that proves whether a file path or HDF5 schema is valid.
