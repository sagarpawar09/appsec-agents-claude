# Security policy

This repository ships Claude Code agent prompts, a knowledge base and a hook script that run on users' machines, so changes to it are security-sensitive.

## Reporting a vulnerability
Please **do not** open a public issue. Use GitHub's private reporting instead:
**Security tab → Report a vulnerability** (https://github.com/sagarpawar09/appsec-agents-claude/security/advisories/new).

Examples of what to report:
- a prompt, reference or hook that could make Claude take an unsafe action
- a way to bypass or abuse the secret-blocking hook
- incorrect security guidance that would lead to a vulnerability

## How changes are protected
- `main` and all release tags are protected by rulesets: changes land only through pull requests approved by the code owner (see `.github/CODEOWNERS`). Force pushes and deletion are blocked.
- Secret scanning and push protection are enabled.

## Supported versions
Only the latest commit on `main` is supported.
