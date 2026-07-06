# Two-Axis Review Reference

## Source Skill

Inspired by `mattpocock/skills` `code-review` at inspected commit `66f92b6`. The original project is MIT-licensed.

## Axes

- Standards: repo rules, read-only boundaries, overlay discipline, generated-artifact hygiene, and documented style.
- Spec: the user's current request plus `CURRENT_DECISIONS.md` and `phase_plan.md`.

## Process

1. Identify the fixed point or current diff scope.
2. Identify the request/spec source.
3. Read `chronos-review-guard` reference for project-specific checks.
4. Report findings first, ordered by severity, with exact paths.
5. If no issues are found, state residual risk and unverified runtime coverage.
