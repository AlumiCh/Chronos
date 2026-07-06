---
name: mattpocock-diagnosing-bugs
description: "Use automatically when a Chronos/RMBench command fails, import errors occur, CUDA/PyTorch/mamba_ssm/causal_conv1d checks fail, HDF5 or scaler paths break, train/eval smoke wrappers fail, or a reproduction step is flaky/slow. Do not use for planned documentation edits, algorithm explanation, full benchmark runs, or speculative fixes without a reproducible signal."
---

# mattpocock Diagnosing Bugs Adapter

Use this project-level adapter for a disciplined reproduce-minimize-fix loop inspired by `mattpocock/skills`.

For Chronos-specific paths and boundaries, pair it with `chronos-data-smoke`, `chronos-train-eval-smoke`, or `chronos-review-guard`.

Read `references/debug-loop.md` before changing code or wrappers to fix a failure.
