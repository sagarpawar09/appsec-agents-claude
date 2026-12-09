# owasp-appsec

A team of eight application-security agents for Claude Code, grounded in the OWASP Cheat Sheet Series: security-architect, secure-code-reviewer, secure-coder, identity-access-specialist, api-security-specialist, devsecops-engineer, ai-security-specialist and security-test-engineer. Commands: `/owasp-appsec:secure-sdlc` (orchestrates the whole team), `/owasp-appsec:threat-model`, `/owasp-appsec:secure-review` and `/owasp-appsec:owasp`. A PreToolUse hook blocks hardcoded secrets (needs `python3`). See the repository root README for installation and enterprise rollout.

## Install

```bash
claude plugin marketplace add sagarpawar09/appsec-agents-claude
```

```bash
claude plugin install owasp-appsec@appsec-agents-claude
```
