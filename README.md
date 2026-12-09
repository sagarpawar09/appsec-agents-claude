# AppSec Agents for Claude Code

> A team of application-security agents for [Claude Code](https://claude.com/claude-code), grounded in the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/).
> Community project, **not affiliated with or endorsed by the OWASP Foundation**.

An enterprise-ready Claude Code plugin (`owasp-appsec`) that gives every developer a **team of application-security agents** grounded in the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) (all 143 sheets indexed, with condensed, actionable guidance for the core domains).

It covers the secure SDLC end to end: **design → code → review → fix → test → pipeline**.

## What's inside

```
appsec-agents-claude/
├── .claude-plugin/marketplace.json        # internal marketplace definition
├── enterprise/                            # rollout templates (managed settings, repo settings, CI)
└── plugins/owasp-appsec/
    ├── .claude-plugin/plugin.json
    ├── agents/                            # the team (8 specialists)
    ├── commands/                          # /secure-sdlc, /threat-model, /secure-review, /owasp
    ├── hooks/                             # guardrail: block hardcoded secrets
    └── skills/owasp-cheatsheets/          # knowledge base distilled from OWASP
        ├── SKILL.md                       # routing table + universal principles
        └── references/                    # 12 domain references + full catalog
```

### The agent team
| Agent | Role | Writes code? |
|---|---|---|
| `security-architect` | Threat modeling (STRIDE), abuse cases, attack surface, zero trust, cloud, microservice and multi-tenant design | Docs only |
| `secure-code-reviewer` | Source→sink review, mapped to OWASP Top 10, CWE and cheat sheet | No (read-only) |
| `secure-coder` | Implements features and fixes using secure patterns, adds regression tests | Yes |
| `identity-access-specialist` | Authn, sessions, MFA, passkeys, OAuth2/OIDC, SAML, JWT, RBAC/ABAC, IDOR, tenancy | Yes |
| `api-security-specialist` | REST, GraphQL, gRPC, WebSocket, webhooks, SSRF, CORS, rate limiting, mass assignment | Yes |
| `devsecops-engineer` | CI/CD, GitHub Actions, IaC, Docker, Kubernetes, serverless, secrets, SBOM and supply chain | Yes |
| `ai-security-specialist` | Prompt injection, AI agents, MCP, RAG, model ops, AI-assisted coding | Yes |
| `security-test-engineer` | Authorization matrices, IDOR and tenant tests, injection, session and abuse-case tests | Yes (tests) |

Claude picks agents automatically from their descriptions, or you can name one: *"use the api-security-specialist to review our GraphQL schema"*.

### Commands
| Command | What it does |
|---|---|
| `/owasp-appsec:secure-sdlc <feature\|path\|PR> [--design-only\|--review-only\|--fix]` | **Orchestrator.** Triages the target, runs the relevant specialists in parallel, de-duplicates findings into one report, then (with approval) fixes them and adds tests |
| `/owasp-appsec:threat-model <description\|path>` | STRIDE threat model with a Mermaid DFD, risk table and testable security requirements |
| `/owasp-appsec:secure-review [path\|PR\|commit]` | Secure code review of your diff (adds DevSecOps or AI specialists when relevant) |
| `/owasp-appsec:owasp <question>` | Ask "what does OWASP recommend for X?" and get a cited answer with code for your stack |

### Guardrail hook
`hooks/block_secrets.py` runs before every `Write`/`Edit`. It **blocks** high-confidence secrets (private keys, AWS/GitHub/GitLab/Slack/Stripe/Google/Anthropic/OpenAI keys, DB URLs with passwords) and tells Claude to load them from env vars or a secrets manager instead. Allow-list fixture paths with `OWASP_SECRETS_ALLOWLIST="**/tests/fixtures/**"`. Requires `python3`.

## Install (2 commands)

```bash
claude plugin marketplace add sagarpawar09/appsec-agents-claude
```

```bash
claude plugin install owasp-appsec@appsec-agents-claude
```

To hack on it locally instead, clone the repo and run `claude plugin marketplace add ./appsec-agents-claude`.

Then, inside any project:
```
/owasp-appsec:threat-model a multi-tenant invoicing API with Stripe webhooks and SSO
/owasp-appsec:secure-review
/owasp-appsec:secure-sdlc src/payments --fix
```

## Enterprise rollout

1. **Host it**: install straight from `sagarpawar09/appsec-agents-claude`, or fork it into an internal Git repo owned by your AppSec team so you can add company standards. Protect the main branch with required AppSec review, because these prompts *are* your security policy.
2. **Distribute**:
   - *Org-wide (recommended)*: deploy `enterprise/managed-settings.example.json` through MDM. It registers the marketplace, enables the plugin for everyone, and denies reading `.env`, key and secret files.
   - *Per repository*: commit `enterprise/project-settings.example.json` as `.claude/settings.json`.
3. **Shift left in CI**: copy `enterprise/github-action-secure-review.yml` to run the reviewer on every PR. Check the action's input names against the current `anthropics/claude-code-action` docs, and pin the actions to commit SHAs.
4. **Customize for your org** (this is where most of the value is):
   - Add your internal standards to the references, e.g. "approved crypto library: X", "all services use AuthZ SDK Y", "log schema Z", data-classification levels, and fix SLAs in `report-format.md`.
   - Add a `references/company-standards.md` and a row for it in the `SKILL.md` routing table.
   - Wire findings into your tracker (Jira/Linear MCP) from the `/secure-sdlc` deliver step.
5. **Version and measure**: bump `version` in `plugin.json` on each change; track adoption, findings per PR, and time to remediation.

## Keeping the knowledge current
The OWASP series changes often. The references are condensed paraphrases; agents fetch the live sheet (URLs in `references/00-catalog.md`) when they need more depth, and the live sheet wins if they disagree. Review the references quarterly against the [OWASP index](https://cheatsheetseries.owasp.org/Glossary.html).

## Limitations
- The agents support, but do not replace, SAST/SCA/DAST tooling, penetration tests and human AppSec review for high-risk systems.
- Findings from the LLM should be verified. The reviewer is instructed to cite evidence and mark uncertain items as "Needs verification".
- The secret-scanning hook is a high-confidence guardrail, not a full secret scanner. Keep gitleaks or trufflehog in pre-commit and CI.

## Contributing
Issues and pull requests are welcome, especially corrections where a reference drifts from the live OWASP cheat sheet, new language or framework pitfalls, and better eval cases.

## License & attribution
This repository is licensed under [CC BY-SA 4.0](LICENSE). The security guidance is adapted (paraphrased and condensed) from the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) by the OWASP Foundation and contributors, which is also licensed CC BY-SA 4.0. OWASP® is a registered trademark of the OWASP Foundation; this project is not affiliated with or endorsed by it.
