# Research Adapter Reference

## Source Skill

Inspired by `mattpocock/skills` `research` at inspected commit `66f92b6`. The original project is MIT-licensed.

## Project Use

- Prefer primary sources: official OpenAI docs for Codex skills, official Chronos/RMBench README and source files, upstream arXiv pages, package docs, and release notes.
- Capture source URLs or file paths with each external claim.
- Do not let external docs override current local phase status; `phase_plan.md` remains the status source.

## Output

- For small answers, cite sources in the final response.
- For durable research, write a concise report under `repro/chronos_rmb/reports/` only if requested or needed by the current task.
