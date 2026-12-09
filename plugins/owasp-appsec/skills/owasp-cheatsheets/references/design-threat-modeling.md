# Secure design & threat modeling

Sources: Threat Modeling, Abuse Case, Attack Surface Analysis, Secure Product Design, Business Logic Security, Zero Trust Architecture, Secure Cloud Architecture, Microservices Security, Multi Tenant Security, Network Segmentation, Legacy Application Management (see `00-catalog.md` for URLs).

## Threat modeling: four questions
1. **What are we working on?** Data flow diagram: external entities, processes, data stores, data flows, trust boundaries.
2. **What can go wrong?** STRIDE per element and per boundary crossing:
   | Threat | Property violated | Typical control |
   |---|---|---|
   | **S**poofing | Authentication | Strong authn, MFA, mTLS, signed tokens |
   | **T**ampering | Integrity | Input validation, signatures/MACs, parameterization, immutable logs |
   | **R**epudiation | Non-repudiation | Audit logging with user identity and timestamps, tamper-evident storage |
   | **I**nformation disclosure | Confidentiality | Encryption in transit and at rest, authz, minimal responses, no verbose errors |
   | **D**enial of service | Availability | Rate limits, quotas, timeouts, size limits, autoscaling, circuit breakers |
   | **E**levation of privilege | Authorization | Deny-by-default authz, least privilege, sandboxing |
3. **What are we going to do about it?** Mitigate, eliminate (remove the feature), transfer, or accept (with an owner).
4. **Did we do a good job?** Turn mitigations into tests; revisit when the design changes.

## Attack surface analysis
- Enumerate entry and exit points: UI forms, APIs, file uploads, webhooks, message queues, admin consoles, batch jobs, CI/CD, third-party callbacks, debug endpoints.
- For each: who can reach it (anonymous / authenticated / internal / admin), what data it accepts, what it can change.
- Measure the change in attack surface for every release; any new entry point needs a security review.
- Reduce the surface: remove unused endpoints, features and dependencies; disable debug in production.

## Abuse cases & business logic
- Write "as an attacker I want to…" stories next to user stories. For each, define a countermeasure and a test.
- Common logic flaws: skipping workflow steps, replaying or reordering requests, race conditions on balance, stock or coupon checks (TOCTOU), negative or overflowing quantities, trusting client-side prices, limit bypass through parallel requests, abusing refund or cancellation flows.
- Controls: enforce state machines server-side, use idempotency keys, run atomic transactions or locks around check-then-act, recompute prices and totals server-side, apply per-account velocity limits.

## Secure product design principles
Least privilege, defense in depth, fail securely, secure defaults, separation of duties, minimize attack surface, keep it simple, don't trust services or the client, complete mediation (check every access), open design (no security through obscurity), and security as a requirement from day one, not a phase.

## Zero trust
- No implicit trust from network location; authenticate and authorize every request (users *and* workloads).
- Strong identity for workloads (mTLS, SPIFFE, workload identity federation); short-lived credentials.
- Microsegmentation, continuous verification (device posture, session risk), centralized policy decision points with distributed enforcement.

## Cloud architecture
- Shared responsibility model: know which controls are yours.
- Identity is the perimeter: least-privilege IAM, no long-lived keys, SSO and MFA for consoles, break-glass accounts monitored.
- Private networking for data stores, encryption with managed KMS, centralized logging (e.g. CloudTrail), guardrails via org policies or SCPs.
- Separate accounts or projects per environment and blast-radius domain.

## Microservices
- Edge authn at the gateway **plus** service-level authorization (don't rely only on the gateway).
- Propagate identity with signed internal tokens (not raw headers that any service can forge); mTLS between services.
- Each service owns its data; least-privilege DB credentials per service.
- Centralized, correlated logging (trace IDs); per-service rate limits and timeouts.

## Multi-tenancy
- Derive the tenant ID from the authenticated principal, **never** from a request parameter or header the client controls.
- Enforce isolation at the data layer: row-level security, per-tenant schemas or DBs, or a mandatory tenant filter in the repository layer.
- Isolate caches, queues, search indexes, vector stores, object-storage prefixes and encryption keys per tenant.
- Test cross-tenant access explicitly; prevent noisy-neighbor DoS with per-tenant quotas.

## Network segmentation
- Tiered zones (presentation / application / data / management) with default-deny between them.
- Admin and management interfaces only reachable from a management zone or through a bastion or identity-aware proxy.
- Control egress too: allow-list outbound destinations to limit SSRF and exfiltration.

## Legacy applications
- Keep an inventory with an owner, data classification and exposure.
- Compensating controls: WAF or virtual patching, network isolation, extra monitoring, access restrictions; plan the decommission or migration.
