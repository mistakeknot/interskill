# Persuasion Principles — Authoring Guidance & Testing Context

## For Skill Authoring: Prefer Direct, Testable Rules

Do **not** pad new skills with rhetorical persuasion tables, ALL-CAPS mandates (`YOU MUST`, `NO EXCEPTIONS`), or social-proof/scarcity framing. Modern frontier models follow concrete, directly stated rules and executable checks more reliably and at lower token cost than persuasive boilerplate.

Instead, follow [be-clear-and-direct.md](be-clear-and-direct.md) and [executable-code.md](executable-code.md):
- State the exact trigger, required command or action, and fail-closed boundary plainly.
- Put validation in deterministic scripts or structural tests rather than prose warnings.
- Keep `SKILL.md` concise; move edge-case catalogs into lazy `references/`.

## Why Pressure Scenarios Still Matter in Testing

Psychological pressure types (time urgency, sunk cost, authority override, social discomfort) remain useful when designing **adversarial test scenarios** to check whether a skill holds under realistic stress — not as rhetorical style to copy into skill prose. See [testing-skills-with-subagents.md](testing-skills-with-subagents.md) for how to build RED/GREEN pressure tests.

## Historical Citations

- **Cialdini, R. B. (2021).** *Influence: The Psychology of Persuasion* — taxonomy of authority, commitment, scarcity, social proof, unity, reciprocity, and liking.
- **Meincke, L., Shapiro, D., Duckworth, A. L., Mollick, E., Mollick, L., & Cialdini, R. (2025).** *Call Me A Jerk: Persuading AI to Comply with Objectionable Requests* — showed that social-pressure framing alters LLM compliance in adversarial prompts, explaining why realistic pressure scenarios expose weak rules during skill testing.
