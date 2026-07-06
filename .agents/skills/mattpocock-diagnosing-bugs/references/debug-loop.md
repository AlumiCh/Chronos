# Debug Loop Reference

## Source Skill

Inspired by `mattpocock/skills` `diagnosing-bugs` at inspected commit `66f92b6`. The original project is MIT-licensed.

## Process

1. Reproduce with the shortest command that reaches the reported failure.
2. Minimize inputs, paths, config, and runtime scale one variable at a time.
3. List 2-4 falsifiable hypotheses before editing.
4. Add temporary instrumentation only where it separates hypotheses.
5. Fix the smallest confirmed cause.
6. Re-run the original smoke command and remove temporary instrumentation.

## Chronos Boundaries

- Do not patch official `RMBench/**` code unless the user explicitly authorizes it.
- Prefer overlay wrappers and copied configs under `repro/chronos_rmb/`.
- Do not use a long training run as the first feedback loop.
