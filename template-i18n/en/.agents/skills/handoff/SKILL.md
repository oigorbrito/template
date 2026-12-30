---
name: handoff
description: Produces a structured, lean summary of the current state for switching sessions or compacting context without losing decisions. Do not use for short tasks finished in the same session.
---

# Session Handoff Protocol

Produce a compact block with only the facts observed in the session:

```markdown
## Handoff
- **Goal:** <current goal in 1 sentence>
- **Done:** <items verified with command/result>
- **Changed files:** <exact paths>
- **Decisions and constraints:** <technical choices made and why>
- **Pending / Blockers:** <what is missing or failed>
- **Exact next step:** <command or file/line to resume immediately>
```

Do not include conversation history or unverified assumptions.
