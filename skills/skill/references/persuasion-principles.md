# Persuasion Principles — Authoring Guidance, Ethical Limits & Testing Context

## For Skill Authoring: Prefer Direct, Testable Rules

Do **not** pad new skills with rhetorical persuasion tables, ALL-CAPS mandates (`YOU MUST`, `NO EXCEPTIONS`), or social-proof/scarcity framing. Prefer plain, concrete rules and executable checks over persuasive boilerplate:
- State the exact trigger, required command or action, and fail-closed boundary directly (see `be-clear-and-direct.md` and `executable-code.md`).
- Put validation in deterministic scripts or structural tests rather than prose warnings.
- Keep `SKILL.md` concise; move edge-case catalogs into lazy `references/`.

## Ethical Limits (Apply Whenever Framing or Pressure Is Used)

- **Never use liking for compliance:** avoid it for discipline enforcement; it conflicts with honest feedback culture and creates sycophancy.
- **Avoid manipulative reciprocity:** use sparingly at most (almost always avoid in skills).
- **Avoid persuasion in reference docs** (clarity only) and avoid heavy authority in collaborative or guidance skills.
- **Legitimate purposes only:** ensuring critical practices are followed, creating effective documentation, and preventing predictable failures.
- **Illegitimate — never use:** manipulation for personal gain, creating false urgency, or guilt-based compliance.
- **The test:** *Would this technique serve the user's genuine interests if they fully understood it?*

## Why Pressure Scenarios Still Matter in Testing

Psychological pressure types (time urgency, sunk cost, authority override, social discomfort) remain useful when designing **adversarial test scenarios** to check whether a skill holds under realistic stress — not as rhetorical style to copy into skill prose. Use `testing-skills-with-subagents.md` for building RED/GREEN pressure tests.

## Historical Citations

- **Cialdini, R. B. (2021).** *Influence: The Psychology of Persuasion* — taxonomy of authority, commitment, scarcity, social proof, unity, reciprocity, and liking.
- **Meincke, L., Shapiro, D., Duckworth, A. L., Mollick, E., Mollick, L., & Cialdini, R. (2025).** *Call Me A Jerk: Persuading AI to Comply with Objectionable Requests* — showed that social-pressure framing alters LLM compliance in adversarial prompts, explaining why realistic pressure scenarios expose weak rules during skill testing.
