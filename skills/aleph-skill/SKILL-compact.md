---
name: aleph-skill
description: Aleph* skill authoring, TDD pressure testing, and quality auditing (progressive disclosure, compact parity, shims); supersedes interskill:{skill,audit}.
---

# Aleph Skill (Compact)

Two modes: **`create`/`update`** (default) and **`audit`** ([references/audit-checklist.md](references/audit-checklist.md)).

## `Aleph*` Standards
- **Budgets:** `SKILL.md` ≤4–6 KB (≤8 KB multi-mode), `SKILL-compact.md` ≤2 KB; detailed rubrics/schemas one level deep in `references/`. No skill-dir vs command-stem collisions.
- **Verification & hygiene:** Verify every CLI flag/MCP tool live; use `uv run --project "${CLAUDE_PLUGIN_ROOT}"`; zero hardcoded paths, private hosts, deprecated plugins, or forbidden models; keep tested redirect shims (`≤2 KB`) for legacy names.
- **Frontmatter:** `name`, trigger-rich `description` (≤1024 chars), `disable-model-invocation: true` on side-effect workflows; standard markdown (no XML tags).
- **TDD pressure test:** RED (observe failure without skill) → GREEN (verify compliance with skill) → REFACTOR (close loopholes + add structural test).
- **Planted-Inversion Test Rule:** Tests protecting safety, authority, or fail-closed guardrails MUST assert the meaning-preserving clause (whole rule, polarity, or forbidden inverse), NEVER isolated keyword presence, and include at least one planted-inversion control (e.g., helper on an in-memory mutated string) proving that inverting or weakening the guardrail (flipping `INCOMPLETE`/`PASS`, dropping a mandatory case, or turning a prohibition into permission) causes the test to **FAIL**.

References: `../skill/references/` (`official-spec.md`, `testing-skills-with-subagents.md`, `skill-structure.md`). Supersedes `interskill:skill` and `interskill:audit`.
