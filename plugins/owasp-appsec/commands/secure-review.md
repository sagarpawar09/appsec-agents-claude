---
description: OWASP-grounded secure code review of the current diff, a path, or a PR
argument-hint: "[path | PR number | commit]  (default: uncommitted changes)"
---

Use the `secure-code-reviewer` agent to review: ${ARGUMENTS:-the uncommitted changes in this repository}

If the changes touch CI/CD, Dockerfiles, Kubernetes or IaC, also run `devsecops-engineer` on those files in parallel. If they touch LLM or agent code, also run `ai-security-specialist`. Merge the results into one report ordered by severity, then ask whether to fix the Critical and High findings with `secure-coder`.
