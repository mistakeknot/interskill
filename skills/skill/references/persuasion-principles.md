# Persuasion Principles — Authoring Guidance, Ethical Limits & Testing Context

## For Skill Authoring: Prefer Direct, Testable Rules

Do **not** pad new skills with rhetorical persuasion tables, ALL-CAPS mandates (`YOU MUST`, `NO EXCEPTIONS`), or social-proof/scarcity framing. Prefer plain, concrete rules and executable checks over persuasive boilerplate:
- State the exact trigger, required command or action, and fail-closed boundary directly (see `be-clear-and-direct.md` and `executable-code.md`).
- Put validation in deterministic scripts or structural tests rather than prose warnings.
- Keep `SKILL.md` concise; move edge-case catalogs into lazy `references/`.

## Reciprocity and Liking Limits

### Reciprocity
**What it is:** Obligation to return benefits received.

**How it works:**
- Use sparingly - can feel manipulative
- Rarely needed in skills

**When to avoid:**
- Almost always (other principles more effective)

### Liking
**What it is:** Preference for cooperating with those we like.

**How it works:**
- **DON'T USE for compliance**
- Conflicts with honest feedback culture
- Creates sycophancy

**When to avoid:**
- Always for discipline enforcement

## Limits by Skill Type

| Skill Type | Avoid |
|------------|-------|
| Discipline-enforcing | Liking, Reciprocity |
| Guidance/technique | Heavy authority |
| Collaborative | Authority, Liking |
| Reference | All persuasion |

- **Am I combining too many?** (Don't use all seven)

## Ethical Use

**Legitimate:**
- Ensuring critical practices are followed
- Creating effective documentation
- Preventing predictable failures

**Illegitimate:**
- Manipulating for personal gain
- Creating false urgency
- Guilt-based compliance

**The test:** Would this technique serve the user's genuine interests if they fully understood it?

## Why Pressure Scenarios Still Matter in Testing

Psychological pressure types (time urgency, sunk cost, authority override, social discomfort) remain useful when designing **adversarial test scenarios** to check whether a skill holds under realistic stress — not as rhetorical style to copy into skill prose. Use `testing-skills-with-subagents.md` for building RED/GREEN pressure tests.

## Research Citations

- **Cialdini, R. B. (2021).** *Influence: The Psychology of Persuasion (New and Expanded).* Harper Business — taxonomy of authority, commitment, scarcity, social proof, unity, reciprocity, and liking.
- **Meincke, L., Shapiro, D., Duckworth, A. L., Mollick, E., Mollick, L., & Cialdini, R. (2025).** *Call Me A Jerk: Persuading AI to Comply with Objectionable Requests.* University of Pennsylvania — tested 7 persuasion principles across N=28,000 LLM conversations and reported compliance rising from 33% to 72% with persuasion framing. *(Our inference for skill testing: because social-pressure framing alters LLM compliance on adversarial prompts, realistic pressure scenarios are useful for exposing weak rules during skill testing.)*
