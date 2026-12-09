# Report templates & severity rubric

## Severity rubric
| Severity | Meaning | Examples | Fix SLA (suggested; set by org policy) |
|---|---|---|---|
| **Critical** | Remotely exploitable without authentication (or trivially), leading to RCE, full data breach, or auth bypass at scale | Unauthenticated SQLi, RCE via deserialization, auth bypass, exposed admin, leaked production cloud keys | Before merge / 24–72h in prod |
| **High** | Exploitable by an authenticated user or with moderate effort; significant data exposure or privilege escalation | IDOR on sensitive data, stored XSS, SSRF to metadata, missing authz on admin function, weak password hashing | Before release / 7 days |
| **Medium** | Requires specific conditions or has limited impact | Reflected XSS with CSP, CSRF on low-impact action, verbose errors, missing rate limiting, weak TLS config | 30 days |
| **Low** | Defense-in-depth gaps, hard to exploit | Missing security headers, info leaks via banners, minor logging gaps | 90 days / backlog |
| **Info** | Best-practice suggestion, no direct risk | Refactor to use a central authz helper | Optional |

Adjust for context: internet-facing vs internal, data sensitivity, compensating controls. State any adjustment.

---

## Template: Security Review

~~~markdown
# Security Review — <scope> — <date>

## Summary
- Scope: <files / PR / commit>, stack: <languages, frameworks>
- Result: <n> Critical, <n> High, <n> Medium, <n> Low
- Top risk: <one sentence>

## Findings

### [SEV] <Short title>
- **Location**: `path/to/file.ext:line`
- **Category**: OWASP Top 10 <A0x> · CWE-<id> <name>
- **Reference**: [<Cheat Sheet name>](<url>)
- **Evidence**: <code excerpt or data flow: source → sink>
- **Exploit scenario**: <how an attacker triggers it and what they gain>
- **Fix**: <specific remediation>
  ```<lang>
  // fixed code sketch
  ```
- **Verification**: <test that proves the fix>
- **Confidence**: Confirmed | Needs verification (<what would confirm>)

## Positive observations
- <controls done well>

## Out of scope / not reviewed
- <...>
~~~

---

## Template: Threat Model

~~~markdown
# Threat Model — <system/feature> — <date>

## 1. Scope & context
- Purpose, users/roles, data classification, compliance drivers, assumptions

## 2. Architecture
```mermaid
flowchart LR
  User((User)) -->|HTTPS| Web[Web App]
  subgraph TB1 [Trust boundary: VPC]
    Web --> API[API] --> DB[(Database)]
  end
  API -->|HTTPS| Ext[3rd-party API]
```

## 3. Entry points & assets
| Entry point | Who can reach | Auth | Data |
|---|---|---|---|

## 4. Threats (STRIDE)
| ID | Element / flow | STRIDE | Threat | Likelihood | Impact | Risk | Mitigation (cheat sheet) | Status |
|---|---|---|---|---|---|---|---|---|

## 5. Abuse cases
| As an attacker I want to… | Countermeasure | Test |
|---|---|---|

## 6. Security requirements (testable)
- SR-1: ...

## 7. Residual risks & open questions
~~~

---

## Common CWE mapping
| Issue | CWE | Top 10 (2021) |
|---|---|---|
| SQL injection | CWE-89 | A03 |
| OS command injection | CWE-78 | A03 |
| XSS | CWE-79 | A03 |
| Path traversal | CWE-22 | A01 |
| IDOR / missing authz | CWE-639 / CWE-862 | A01 |
| CSRF | CWE-352 | A01 |
| Broken authentication | CWE-287 | A07 |
| Session fixation | CWE-384 | A07 |
| Weak password hash | CWE-916 | A02 |
| Hardcoded credentials | CWE-798 | A07 |
| Broken / risky crypto | CWE-327 | A02 |
| Missing TLS verification | CWE-295 | A02 |
| XXE | CWE-611 | A05 |
| Insecure deserialization | CWE-502 | A08 |
| SSRF | CWE-918 | A10 |
| Open redirect | CWE-601 | A01 |
| Mass assignment | CWE-915 | A08 |
| Sensitive data in logs | CWE-532 | A09 |
| Missing security logging | CWE-778 | A09 |
| Unrestricted file upload | CWE-434 | A04 |
| Race condition (TOCTOU) | CWE-367 | A04 |
| Prompt injection | CWE-1427 | — (OWASP LLM01) |
