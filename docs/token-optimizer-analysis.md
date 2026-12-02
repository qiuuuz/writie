# Reverse engineering: Token Optimizer and Skripsi DOCX

## Findings from the repository

The project is more than a single `SKILL.md`. Its Codex implementation has three layers:

1. **Conversation workflow.** The skill selects the correct runtime path, gathers status, presents findings, asks before changing setup, and verifies the result.
2. **Measurement and context tooling.** `measure.py` provides status and quality reports, configuration checks, before/after measurements, scans for large or duplicate text, and bounded retrieval of archived tool output. It also reads local Codex session data, so it is not a no-access utility.
3. **Plugin and runtime hooks.** Codex setup separates installing the plugin from registering its hooks. The hooks run on events such as session start, before context compaction, tool use, and turn completion. The Codex guide calls for restarting and checking the hooks after installation. The upstream project is therefore a runtime integration that changes Codex configuration, not just a set of agent instructions.

Sources reviewed:

- [README and installation overview](https://github.com/alexgreensh/token-optimizer)
- [Main skill](https://github.com/alexgreensh/token-optimizer/blob/main/skills/token-optimizer/SKILL.md)
- [Codex workflow](https://github.com/alexgreensh/token-optimizer/blob/main/skills/token-optimizer/references/codex-workflow.md)
- [Codex setup guide](https://github.com/alexgreensh/token-optimizer/blob/main/docs/codex.md)
- [Hook manifest](https://github.com/alexgreensh/token-optimizer/blob/main/hooks/hooks.json)
- [`measure.py` implementation](https://github.com/alexgreensh/token-optimizer/blob/main/skills/token-optimizer/scripts/measure.py)
- [Upstream license](https://github.com/alexgreensh/token-optimizer/blob/main/LICENSE)

## Adaptation for thesis work

**Inference for Skripsi DOCX:** the useful part is keeping task context compact and recoverable without losing evidence. This skill applies that idea by:

- reading relevant parts of a guide and then checking every applicable rule during the final audit;
- retaining a short record of each rule, its source location, the decision, verification status, and next action;
- working chapter by chapter and keeping a small checkpoint for continuation;
- limiting tool output to needed sections, then reopening the source before verifying citations or exact requirements;
- making academic integrity, citations, completeness, and final review more important than token reduction.

## Integration boundary and originality

The `skripsi-docx` package does not copy or include Token Optimizer code, hooks, assets, or instruction text. It does not install hooks, collect telemetry, read session logs, change Codex settings, or install Token Optimizer. The context-saving instructions were written specifically for thesis work. The upstream plugin remains optional and separate.
