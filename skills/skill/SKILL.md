---
name: skill
description: Deprecated compatibility shim redirecting to interskill:aleph-skill (create/update mode).
---

# Creating Skills & Commands (Compatibility Shim)

> **Deprecated:** `interskill:skill` has been consolidated into **`interskill:aleph-skill`** (`create` / `update` mode). Load and follow `interskill:aleph-skill` instead. Authoring reference files remain in `references/`.

## Minimal Inline Fallback

Keep `SKILL.md` thin (`≤6 KB`) + `SKILL-compact.md` (`≤2 KB`), avoid XML tags and hardcoded paths, put deep docs one level down in `references/`, verify CLI flags live, and run RED/GREEN/REFACTOR pressure tests before shipping.
