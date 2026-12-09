---
name: owasp-cheatsheets
description: Secure-development knowledge base distilled from the OWASP Cheat Sheet Series (143 sheets). Use whenever designing, writing, reviewing or testing security-sensitive code or infrastructure — authentication, sessions, authorization, input handling and injection, XSS/CSRF/headers, APIs, crypto and secrets, logging, CI/CD, containers, IaC, supply chain, AI/LLM/agents — or when asked "what does OWASP recommend for X?".
---

# OWASP Cheat Sheets knowledge base

Condensed, actionable guidance from the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), organized so agents load only what the task needs.

## How to use
1. Pick the reference file(s) for the task from the routing table below, and read only those.
2. Apply the checklists to the specific code or design in front of you.
3. Cite the cheat sheet by name and URL in every finding or recommendation.
4. If you need more depth than the reference gives (protocol details, edge cases, language specifics), WebFetch the sheet's URL from `references/00-catalog.md`. The live sheet is the source of truth if it disagrees with this summary.

## Routing table
| Task touches… | Read |
|---|---|
| New system/feature design, threat modeling, abuse cases, business logic, cloud/microservice/multi-tenant architecture | `references/design-threat-modeling.md` |
| Login, passwords, MFA, passkeys, password reset, sessions, cookies, JWT, OAuth2/OIDC, SAML | `references/authentication-session.md` |
| Permissions, roles, IDOR, tenant isolation, mass assignment, service identity, authz testing | `references/authorization.md` |
| SQL/NoSQL/LDAP/OS command/XPath/template injection, XXE, deserialization, file upload, path traversal, input validation, prototype pollution | `references/injection-input.md` |
| HTML output, XSS, CSP, CSRF, clickjacking, security headers, HSTS, CORS, redirects, third-party JS, front end | `references/web-client.md` |
| REST, GraphQL, gRPC, WebSocket, webhooks, SSRF, DoS and rate limiting, request smuggling, payments | `references/api-services.md` |
| Encryption, hashing, keys, secrets, TLS, PQC, privacy and PII, logging, error handling | `references/crypto-secrets-data.md` |
| CI/CD, GitHub Actions, IaC, Docker, Kubernetes, serverless, dependencies, SBOM, npm | `references/infra-supply-chain.md` |
| LLM calls, prompt injection, AI agents, MCP, RAG, model ops, AI-assisted coding | `references/ai-llm.md` |
| Language- or framework-specific pitfalls (Java, .NET, Node, JS/TS, React, Next.js, Python/Django/FastAPI, Rails, PHP/Laravel/Symfony, C/C++) | `references/languages-frameworks.md` |
| Running a code review | `references/secure-code-review.md` |
| Report templates and severity rubric | `references/report-format.md` |
| Full list of sheets, URLs, and the OWASP Top 10 mapping | `references/00-catalog.md` |

## Universal principles (apply everywhere)
- **Deny by default; least privilege** for users, services, tokens, containers and CI jobs.
- **Validate input with allow-lists at trust boundaries; encode output for its context at the sink.** Neither replaces the other.
- **Parameterize** every interpreter call (SQL, LDAP, OS, templates); never build one by string concatenation.
- **Use vetted platform controls** for crypto, sessions, password hashing, CSRF and escaping. Never roll your own.
- **Defense in depth**: assume any single control fails.
- **Fail securely**: generic messages to users, detailed and sanitized logs for operators.
- **No secrets in code, logs, URLs or prompts.**
- **Secure defaults**: the safe configuration is the one you get without extra effort.
