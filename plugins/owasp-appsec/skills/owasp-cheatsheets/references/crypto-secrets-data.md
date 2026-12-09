# Cryptography, secrets, data protection, logging & errors

Sources: Cryptographic Storage, Key Management, Secrets Management, Transport Layer Security, Transport Layer Protection, TLS Cipher String, Pinning, Post Quantum Cryptography, User Privacy Protection, Logging, Logging Vocabulary, Error Handling, Database Security.

## Cryptographic storage
- First: **don't store what you don't need**. Classify data and minimize it.
- Symmetric: **AES-256-GCM** (or ChaCha20-Poly1305), an authenticated mode, unique nonce/IV per encryption (never reuse with GCM). No ECB; no unauthenticated CBC.
- Asymmetric: ECC (Curve25519/Ed25519, P-256) or RSA ≥ 3072 bits with OAEP (encryption) or PSS (signatures).
- Hashing for integrity: SHA-256 or above; HMAC-SHA-256 for MACs. Passwords: see `authentication-session.md` (Argon2id etc.).
- Randomness: CSPRNG only (`secrets`, `crypto.randomBytes`, `SecureRandom`, `RandomNumberGenerator`), never `Math.random` or `random`.
- Use high-level, well-reviewed libraries (libsodium/NaCl, Tink, platform crypto) instead of composing primitives yourself.
- Envelope encryption: data keys encrypted by a KMS-held key-encryption key.

## Key management
- Keys live in a KMS or HSM, not in code, config or the DB next to the data. Separate keys by purpose and environment.
- Define a key lifecycle: generation, distribution, rotation (scheduled, and immediately on compromise), revocation, destruction. Support multiple active key versions (`kid`).
- Restrict and audit key usage (who can decrypt), with separation of duties for key custodians.

## Secrets management
- Centralize in a secrets manager (HashiCorp Vault, AWS Secrets Manager, GCP Secret Manager, Azure Key Vault, k8s External Secrets).
- Prefer **dynamic, short-lived credentials** (DB creds issued on demand, OIDC to the cloud) over static secrets; automate rotation.
- Never in source code, images, CI logs, URLs, client-side code or tickets. Pre-commit and CI secret scanning; when one leaks, **rotate first**, then clean the history.
- Least-privilege access per workload; audit access; plan for break-glass.
- In CI/CD: masked, scoped secrets; OIDC federation; no secrets exposed to fork PRs.

## Transport security
- TLS 1.2 minimum, TLS 1.3 preferred; disable SSLv3, TLS 1.0 and 1.1. Strong cipher suites (AEAD: AES-GCM, ChaCha20-Poly1305) with forward secrecy (ECDHE).
- Valid certificates from a trusted CA, automated renewal (ACME), full chain, SAN matching the hostname; certificate keys of at least RSA 2048 or ECDSA P-256.
- TLS everywhere, including internal service traffic and DB connections (verify certificates; no `verify=False`, `rejectUnauthorized: false` or `InsecureSkipVerify`).
- HSTS on web apps; no mixed content.
- **Pinning**: generally avoid for web; consider it only for mobile or thick clients you control, pin to the public key (SPKI) with backup pins and an update path.

## Post-quantum readiness
- Inventory cryptography (a crypto bill of materials) and design for crypto-agility (algorithms configurable, versioned).
- Prioritize long-lived confidential data ("harvest now, decrypt later"): adopt hybrid key exchange (e.g. X25519 + ML-KEM) as libraries and protocols support it; track NIST standards (ML-KEM, ML-DSA, SLH-DSA). Symmetric AES-256 and SHA-384 or above remain adequate.

## Privacy & PII
- Data minimization, purpose limitation, retention limits with automatic deletion; record legal basis and consent where required.
- Encrypt sensitive data at rest and in transit; pseudonymize or tokenize where possible; mask in UIs and logs.
- Support data subject rights (access, export, deletion) across all stores, backups and third parties included.
- Strong transport security and minimal third-party tracking; publish what you collect.

## Database security
- Not reachable from the internet; TLS connections; least-privilege accounts per application or service; no default credentials; restrict admin access; encryption at rest; audit logging; patched; backups encrypted and tested.

## Logging
- **Log security events**: authentication success and failure, MFA changes, password changes and resets, authorization failures, input validation failures, session anomalies, admin and privileged actions, data exports, configuration changes, high-value transactions.
- Each event includes: timestamp (UTC), event type (use the vocabulary below), user or service identity, source IP, resource, outcome, correlation or trace ID.
- **Never log**: passwords, session IDs, tokens, API keys, encryption keys, full card numbers, sensitive PII or health data. Mask or hash instead.
- Prevent log injection: encode CR/LF and delimiters; use structured (JSON) logging.
- Ship logs to a centralized, append-only or tamper-evident store with access control and retention; alert on suspicious patterns; synchronize clocks.

## Logging vocabulary (examples)
`authn_login_success`, `authn_login_fail`, `authn_login_lock`, `authn_password_change`, `authn_token_revoked`, `authz_fail`, `authz_admin`, `session_created`, `session_expired`, `input_validation_fail`, `malicious_excess_404`, `privilege_permissions_changed`, `sensitive_read`, `user_created`, `user_deleted`, `sys_startup`, `sys_shutdown`, `upload_complete`.

## Error handling
- A global exception handler returns **generic messages** with a correlation ID; no stack traces, SQL errors, paths, versions or internal hostnames to clients.
- Log the details server-side (sanitized). Fail closed: an exception in an authorization or validation path must deny.
- Disable debug modes in production (`DEBUG=False`, no Whoops/Werkzeug debugger, `customErrors` on).
