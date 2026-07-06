# Chronos Train Eval Smoke Reference

## Inputs

- Current phase state from `phase_plan.md`.
- Overlay paths under `repro/chronos_rmb/`.
- Read-only upstream code under `RMBench/policy/Chronos/`.
- Environment variables for repo, data, and output roots.

## Process

1. Check the current target stage before running anything.
2. For environment checks, use import-only commands for `torch`, `mamba_ssm`, and `causal_conv1d`.
3. For training, route local changes through `repro/chronos_rmb/scripts/` and copied configs under `repro/chronos_rmb/configs/`.
4. For checkpoint work, confirm save/load paths before starting a run.
5. For eval, cap episodes and make outputs land under the overlay or ignored upstream output directories.
6. Capture command, environment, log path, and failure reason in a report when a smoke run is requested.

## Boundaries

- Do not start long training or full benchmark evaluation unless explicitly requested.
- Do not edit `train_par_3D_IMLE_EE.py`, `deploy_policy.py`, `deploy_policy.yml`, or task configs by default.
- Do not claim numerical reproduction from smoke tests.
- Do not treat Schrödinger, Madelung, quantum potential, or bridge derivations as prerequisites for running the code.

## Outputs

- One runnable command at a time, with expected output and failure interpretation.
- Verified checkpoint/log paths or a clear missing-path diagnosis.
- Separate results into run-verified, static-checked, and not-yet-verified.

## Collaboration With mattpocock Skills

- Use diagnosing-bugs style loops for failures: reproduce, minimize, hypothesize, instrument, fix only after a tight signal exists.
- Use TDD only for persistent overlay wrappers or scripts where a small behavior test is worth keeping.
- Keep this skill project-specific; generic debugging and generic test design belong to the mattpocock skills if they are installed.
