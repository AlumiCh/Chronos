---
name: chronos-train-eval-smoke
description: "Use automatically when working in this Chronos/RMBench repo on Chronos training or evaluation smoke tests, train_par_3D_IMLE_EE.py, mamba_policy_par_3D_IMLE.py, mamba_controller.py, deploy_policy.py, deploy_policy.yml, eval.sh, checkpoints, logs, CUDA, PyTorch, mamba_ssm, causal_conv1d, IMLE, Mamba, or short 1-5 episode eval. Do not use for long training, paper-table reproduction, algorithm rewrites, real robot deployment, or editing official RMBench code/config originals."
---

# Chronos Train Eval Smoke

Use this skill for short Chronos training/evaluation verification through the local overlay.

Before acting, read:

1. `CURRENT_DECISIONS.md`
2. `phase_plan.md`
3. `REPO_MAP.md`

Then read `references/smoke-workflow.md` before preparing wrapper commands, env checks, checkpoint paths, or eval smoke runs.

Prefer commands that can fail quickly and explain one missing dependency, path, or config at a time.
