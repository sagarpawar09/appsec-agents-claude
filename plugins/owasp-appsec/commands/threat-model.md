---
description: Produce a STRIDE threat model for a feature, system, or the current codebase using OWASP guidance
argument-hint: "<feature or system description, or path>"
---

Use the `security-architect` agent to produce a threat model for: $ARGUMENTS

If the argument is empty, threat-model the current repository: derive the architecture from the code. Return the agent's threat model to the user and highlight the top 5 risks and the open questions.
