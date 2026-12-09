# Authorization & access control

Sources: Authorization, Access Control, Authorization Patterns, Authorization Decisions And Output Handling, Authorization Policy And Data Distribution, Authorization Regression Testing, Authorization Testing Automation, Insecure Direct Object Reference Prevention, Transaction Authorization, Identity Propagation Patterns, Workload Identity Federation, Mass Assignment, Multi Tenant Security.

## Core rules
- **Deny by default.** Every route, RPC, GraphQL resolver, message handler and admin action requires an explicit authorization decision.
- **Check on every request, server-side.** Hiding UI elements is not access control.
- **Centralize** the policy (middleware, policy engine such as OPA/Cedar/Casbin, or framework guards) rather than ad-hoc `if` checks scattered through handlers.
- **Least privilege** and separation of duties; review role assignments periodically.
- Prefer **ABAC/ReBAC** (attributes and relationships: owner, org, tenant, resource state) over coarse RBAC alone for object-level decisions.
- Fail closed on errors in the policy engine.
- Log authorization failures (as `authz_fail` events) and alert on spikes.

## Object-level authorization (IDOR / BOLA)
- For every access by identifier: confirm that the *current principal* may perform *this action* on *this object*. Typical pattern: scope the query (`WHERE id = ? AND owner_id = ?`), or load the object and then check the policy.
- Random or UUID IDs reduce enumeration but **do not replace** authorization checks.
- Indirect reference maps (per-session index → real ID) are an option for sensitive cases.
- Apply the same checks to bulk endpoints, exports, file downloads, websockets and background jobs.

## Function-level authorization
- Admin and privileged functions are separately guarded; don't rely on obscure URLs.
- Check the HTTP method too (GET vs DELETE on the same path).

## Output handling
- Filter response fields by the caller's permissions (field-level authorization); don't return full DB entities.
- Avoid revealing the existence of resources the caller can't access (return 404 instead of 403 where appropriate).

## Mass assignment
- Bind only allow-listed fields (DTOs or explicit schemas); never bind request bodies directly to ORM models.
- Make sensitive fields (`role`, `is_admin`, `owner_id`, `tenant_id`, `price`, `status`) non-bindable.
- Framework examples: Rails strong parameters, Django forms/serializers with explicit `fields`, Spring `@InitBinder` allowed fields or DTOs, Pydantic models with `extra="forbid"`.

## Multi-tenant isolation
- Tenant context comes from the authenticated token or session, never from a client-supplied header or parameter.
- Enforce it in a layer every query passes through (repository base class, ORM global scope, DB row-level security).
- Separate keys, caches, indexes and storage prefixes per tenant; test cross-tenant access.

## Transaction authorization (high-risk actions)
- Step-up authentication or transaction signing for money movement, privilege changes and data export.
- Show the user the transaction details they are approving (what you see is what you sign); bind the approval to those exact details; make it single-use and time-limited.
- Enforce server-side that every step happened in order; rate limit attempts.

## Service and workload identity
- Services authenticate to each other with mTLS or signed short-lived tokens (OIDC / workload identity federation). No shared static API keys or long-lived cloud keys.
- Propagate end-user identity downstream as a signed token (e.g. token exchange), not as a plain `X-User-Id` header that any internal caller can set.
- Each service validates the caller *and* the end-user context before acting.

## Policy distribution
- Version policies as code, review and test them, and distribute them to enforcement points with integrity protection; define cache TTLs and behavior when policy data is stale (fail closed for sensitive operations).

## Testing authorization
- Build a matrix of **roles/users × endpoints/actions × expected result**, and automate it in CI.
- Always test: user A → user B's object; tenant X → tenant Y; low role → admin function; unauthenticated → every endpoint; method swaps; ID tampering in path, query, body and headers.
- Re-run on every change (authorization regression). Tools: framework test clients; Burp Autorize-style replay with multiple sessions.
