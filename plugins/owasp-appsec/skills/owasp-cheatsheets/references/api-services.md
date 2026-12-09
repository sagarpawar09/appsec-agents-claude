# APIs & services

Sources: REST Security, REST Assessment, GraphQL, gRPC Security, WebSocket Security, Webhook Security, Web Service Security, Server Side Request Forgery Prevention, HTTP Request Smuggling Prevention, Denial of Service, Bot Management and Anti-Automation, Third Party Payment Gateway Integration, Microservices Security.

## REST baseline
- HTTPS only (TLS 1.2+, prefer 1.3); HSTS.
- Authenticate every endpoint (OAuth2/OIDC bearer tokens, mTLS for service-to-service). API keys identify *clients*, not users, and must not be the only control for sensitive data.
- Authorize per endpoint **and per object** (see `authorization.md`).
- Validate request bodies against a schema; reject unknown fields; enforce `Content-Type` (reject unexpected types with 415); limit request size.
- Restrict HTTP methods per route (405 otherwise).
- Responses: explicit `Content-Type`, `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` for sensitive data, no stack traces or internal IDs leaked; return only the fields the client needs.
- Never put sensitive data (tokens, passwords, PII) in URLs, because URLs are logged.
- Use consistent, minimal error codes (401 vs 403 vs 404 chosen deliberately).
- Keep an inventory of APIs; retire old versions; don't leave shadow or debug endpoints deployed.

## GraphQL
- Disable introspection and field suggestions in production (or restrict them to authenticated internal users).
- Limit query **depth**, **complexity/cost**, **aliases** and **batching**; set timeouts and pagination maximums.
- Authorize in resolvers or the data layer (object- and field-level), not only at the gateway; watch nested resolvers that bypass checks.
- Use persisted or allow-listed queries for first-party clients where possible.
- Validate inputs with custom scalars; protect against CSRF if using cookies (reject GET mutations and `application/x-www-form-urlencoded`).

## gRPC
- TLS or mTLS on every channel; auth interceptors for every method (deny by default); per-method authorization.
- Message size limits, deadlines and timeouts, rate limiting; disable server reflection in production.
- Validate protobuf fields (protos give types, not business validation); keep libraries patched.

## WebSocket
- `wss://` only. Authenticate during the handshake (e.g. token or session cookie) **and validate the `Origin` header** (cross-site WebSocket hijacking).
- Authorize every message or action, not just the connection; validate message schemas; limit message size and rate; idle timeouts; re-check authorization when session state changes.

## Webhooks
- **Receiving**: verify the HMAC signature over the raw body with a constant-time compare; check a timestamp (reject if older than about 5 minutes) and the event ID (replay protection); respond fast and process asynchronously; idempotent handlers; re-fetch the authoritative state from the provider's API for critical events.
- **Sending**: sign payloads; per-subscriber secrets with rotation; validate subscriber URLs against SSRF (see below); timeouts and retry with backoff; minimal payloads.

## SSRF
- When the app fetches a user-supplied URL:
  - Allow-list destination hosts or domains and schemes (`https` only) wherever possible.
  - Otherwise: resolve DNS, then **block private, loopback, link-local, metadata (169.254.169.254, fd00:ec2::254) and internal ranges** for IPv4 *and* IPv6; pin the resolved IP for the actual connection (avoid DNS rebinding); disable redirects or re-validate each hop.
  - Network egress controls (proxy or firewall) as the real enforcement layer; use IMDSv2 on AWS.
  - Don't return raw responses or error details to the user.
- Watch hidden SSRF sinks: webhooks, URL previews, PDF and image renderers, XML parsers (XXE), SVG, imports from URL, OAuth/OIDC discovery.

## HTTP request smuggling
- Make front end and back end parse requests identically: prefer HTTP/2 end-to-end; reject ambiguous requests (both `Content-Length` and `Transfer-Encoding`, or malformed headers); normalize at the edge; keep proxies patched.

## Denial of service & anti-automation
- Rate limiting per IP, per user/API key and per tenant, at the edge *and* in the app for expensive operations; quotas; 429 with `Retry-After`.
- Bound everything: request and body size, file size, JSON depth, array lengths, pagination `limit`, regex complexity (ReDoS), query execution time, outbound call timeouts, thread and connection pools.
- Make expensive work asynchronous (queues); cache; use circuit breakers.
- Bots: CAPTCHA or proof-of-work as friction where appropriate, device and behavioral signals, protection for high-value flows (signup, login, checkout, gift cards, inventory).

## Payment gateway integration
- Prefer hosted payment pages or provider SDK tokenization so card data never touches your servers (reduces PCI scope).
- Verify payment status server-to-server (signed webhooks plus an API lookup); never trust client-side "payment success" redirects or amounts.
- Recompute order totals server-side; make payment confirmation idempotent; reconcile.

## Legacy web services (SOAP)
- Validate XML against a schema, harden the parser (XXE), use WS-Security message signing and encryption where required, transport over TLS, limit message size.
