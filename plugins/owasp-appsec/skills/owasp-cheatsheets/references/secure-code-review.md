# Secure code review method

Source: Secure Code Review Cheat Sheet, plus the domain references in this skill.

## Approach
1. **Context first**: what does the app do, what data is sensitive, who are the users and roles, what is the deployment model? Read the threat model if one exists.
2. **Scope**: the diff plus enough surrounding code to trace data flows end to end (handlers → services → data layer → sinks).
3. **Hybrid review**: use tool output (SAST, SCA, secret scanning) as leads, but verify manually; tools miss logic and authorization flaws and raise false positives.
4. **Trace sources to sinks** and check for the right control at each sink.
5. **Review the security mechanisms themselves**: authn, session, authz, crypto, validation and logging code gets extra scrutiny.

## Checklist (scan each changed area)
**Authentication & session**: credentials hashed with an approved algorithm? session rotated on login? generic errors? rate limiting? token validation complete (alg, iss, aud, exp)?
**Authorization**: every new route or resolver protected? object ownership checked? tenant scoping? admin functions guarded? mass assignment prevented?
**Input & injection**: parameterized queries everywhere? no shell with user input? safe XML parser? no unsafe deserialization? file paths canonicalized and contained? uploads validated?
**Output & client**: auto-escaping intact (no raw-HTML bypasses)? URL schemes validated? CSRF protection on cookie-auth state changes? CSP and headers configured? CORS restrictive?
**Outbound calls**: user-influenced URLs protected against SSRF? TLS verification enabled? timeouts set?
**Crypto & secrets**: approved algorithms and modes? CSPRNG? no hardcoded secrets or keys? keys from a KMS or secrets manager?
**Data protection**: sensitive data minimized, encrypted, and excluded from logs and URLs? caching headers on sensitive responses?
**Errors & logging**: generic error responses? fail closed? security events logged with the standard vocabulary? no log injection?
**Business logic**: race conditions on check-then-act? server-side recomputation of prices and limits? state machine enforced? idempotency?
**Dependencies & config**: new dependencies justified, maintained and pinned? debug off? secure defaults? IaC and Dockerfile changes hardened?
**AI features**: untrusted content into prompts? model output into dangerous sinks? tool permissions scoped?

## High-signal grep patterns (starting points, then verify by reading)
- SQL concatenation: `execute\(.*(\+|%|f"|\$\{|format\()`, `raw\(`, `createNativeQuery`, `\$queryRawUnsafe`, `FromSqlRaw`
- Command execution: `exec\(`, `shell=True`, `child_process`, `Runtime.getRuntime`, `os.system`, `popen`, backticks in Ruby/PHP
- Deserialization: `pickle.load`, `yaml.load\(`, `ObjectInputStream`, `BinaryFormatter`, `unserialize\(`, `Marshal.load`
- XSS bypasses: `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, `\|safe`, `mark_safe`, `html_safe`, `raw\(`, `Html.Raw`, `\{!!`
- TLS disabled: `verify=False`, `rejectUnauthorized:\s*false`, `InsecureSkipVerify`, `TrustAllCerts`
- Weak crypto and randomness: `MD5`, `SHA1`, `DES`, `ECB`, `Math.random`, `random\.`(for tokens)
- Secrets: `password\s*=\s*["']`, `api[_-]?key`, `secret`, `BEGIN .*PRIVATE KEY`, `AKIA`
- Redirects and SSRF: `redirect\(.*request`, `requests.get\(.*request`, `fetch\(.*req\.`, `urlopen`
- Eval: `eval\(`, `new Function`, `setTimeout\(["']`

## Severity guidance
Use the rubric in `report-format.md`. Severity reflects exploitability (reachability, authentication required, complexity) × impact (confidentiality, integrity, availability, scale). State your assumptions.
