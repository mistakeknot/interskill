---
name: aleph-skill
description: Unified skill authoring, TDD pressure testing, and quality auditing for Aleph* skills and commands — enforces progressive disclosure, compact parity, portable manifests, and instruction-writing rigor; supersedes interskill:{skill,audit}.
---

# Aleph Skill — Skill Authoring, Pressure Testing & Quality Audit

Create, modernize, and audit agent skills and slash commands across Claude Code, Codex, T3, and Kimi Code using progressive disclosure and TDD-adapted pressure testing.

## Mode Selection

| Mode | Purpose | Lazy References |
|---|---|---|
| **`create` / `update`** (default) | Author or modernize an `aleph-*` skill or slash command | [official-spec.md](../skill/references/official-spec.md), [skill-structure.md](../skill/references/skill-structure.md), [recommended-structure.md](../skill/references/recommended-structure.md), [testing-skills-with-subagents.md](../skill/references/testing-skills-with-subagents.md) |
| **`audit`** | Audit an existing skill against structural, content, anti-pattern, and instruction-writing checklists | [references/audit-checklist.md](references/audit-checklist.md) |

## Sylveste / `Aleph*` Skill Standards

1. **Naming & Layout:** Name modernized skills `aleph-<domain>` in `skills/aleph-<domain>/SKILL.md` (with `SKILL-compact.md`). Use `commands/<name>.md` only for thin single-file workflows, and avoid giving a skill directory and a command file the same basename in one plugin (name collisions cause ambiguous host routing).
2. **Progressive Disclosure & Budgets:**
   - Keep `SKILL.md` thin (`≤4–6 KB`, max `≤8 KB` for complex multi-mode routers) and `SKILL-compact.md` `≤2 KB` (`2,048 B`).
   - Move detailed prompts, schemas, rubrics, and edge-case tables one level deep into `references/` — never deeply nested.
   - Compact parity: `SKILL-compact.md` must never cite skills, flags, or safety gates absent from `SKILL.md`.
3. **Deterministic Scripts & Public Hygiene:**
   - Put parsing, scanning, and validation into tested scripts rather than LLM prose; invoke Python scripts via `uv run --project "${CLAUDE_PLUGIN_ROOT}"` so the target repo's CWD is preserved.
   - Zero hardcoded machine paths (`/home/<user>/`, `/Users/<user>/`, `/root/`), zero private hostnames, zero deprecated plugin refs, zero forbidden model pins (`gpt-6.2*`, stale `gpt-5*`).
   - Verify every documented CLI flag and MCP tool against live code/binaries before committing.
4. **Tested Compatibility Shims:** When replacing legacy `inter*` skills, keep thin redirect shims (`≤2 KB`) with non-circular targets, deprecation notices, and structural tests until telemetry confirms zero callers.

## Authoring & TDD Pressure-Test Workflow

1. **Choose surface:** Single-file command vs skill + lazy `references/` + deterministic `scripts/`.
2. **Write YAML frontmatter:** `name` (matches dir), `description` (concrete "what + when" triggers, ≤1024 chars), plus `disable-model-invocation: true` for side-effect workflows, `allowed-tools` when scoped, `context: fork` when isolated.
3. **Author body:** Standard markdown headings (no XML tags), concrete commands, and explicit failure/fallback rules. Load [be-clear-and-direct.md](../skill/references/be-clear-and-direct.md), [executable-code.md](../skill/references/executable-code.md), or [persuasion-principles.md](../skill/references/persuasion-principles.md) as needed.
4. **TDD Pressure Test ([testing-skills-with-subagents.md](../skill/references/testing-skills-with-subagents.md)):**
   - **RED:** Run a subagent on a realistic pressure scenario *without* the skill; record exact rationalizations/deviations.
   - **GREEN:** Load the skill and verify compliance under the same pressure.
   - **REFACTOR:** Plug remaining loopholes and add automated structural/eval guards (see [Planted-Inversion Test Rule](#planted-inversion-test-rule)).

## Planted-Inversion Test Rule

Every structural or eval test protecting a safety, authority, or fail-closed guardrail in a `SKILL.md` or reference MUST enforce the rule's meaning, not token presence:

- **Assert the meaning-preserving clause:** Guardrail tests MUST assert the **meaning-preserving clause** (whole rule, polarity, or forbidden inverse), NEVER isolated keyword presence (`"INCOMPLETE" in text and "PASS" in text` still passes when the guardrail is flipped).
- **Require a planted-inversion control:** Include at least one **planted-inversion control** — via an assertion helper on an in-memory mutated string (preferred for permanent regression tests) or a verified temporary mutation — proving that inverting or weakening the guardrail (e.g., flipping `INCOMPLETE`/`PASS`, dropping a mandatory case, or turning a prohibition into permission) causes the test to **FAIL**.
- **Audit check:** During `audit` mode, verify guardrail tests against this rule per [references/audit-checklist.md](references/audit-checklist.md#instruction-writing).

## `audit` Mode & Optional Intermesh Manifest Validation

- Load [references/audit-checklist.md](references/audit-checklist.md) and evaluate frontmatter, content quality, anti-patterns, instruction-writing discipline, live CLI accuracy, and `Aleph*` budgets; report findings grouped by severity with exact file:line fixes.
- **Optional Intermesh validation (both `create` and `audit`):** When authoring or auditing a plugin with `intermesh.yaml`, check `command -v intermesh >/dev/null 2>&1` and run `intermesh manifest validate <path>/intermesh.yaml`. If Intermesh is unavailable, skip manifest validation with a brief note rather than blocking.

## Legacy Compatibility

Supersedes `interskill:skill`, `interskill:audit`, and retired duplicates `interplug:{skill,audit}`.
