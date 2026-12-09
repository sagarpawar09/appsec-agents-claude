# Web client & browser security

Sources: Cross Site Scripting Prevention, DOM based XSS Prevention, XSS Filter Evasion, DOM Clobbering Prevention, Content Security Policy, Cross-Site Request Forgery Prevention, Clickjacking Defense, HTTP Headers, HTTP Strict Transport Security, CORS Security, HTML5 Security, XS Leaks, Third Party Javascript Management, Unvalidated Redirects and Forwards, Web Frontend Security, Web Cache Security, Browser Extension Vulnerabilities, Subdomain Takeover Prevention.

## XSS
- **Use a framework that auto-escapes** (React, Angular, Vue, Jinja2 autoescape, Razor, Thymeleaf) and don't bypass it: no `dangerouslySetInnerHTML`, `v-html`, `[innerHTML]`, `|safe`, `{!! !!}`, `html_safe`/`raw`, or `bypassSecurityTrust*` with untrusted data.
- **Encode for the output context**: HTML body (entity encoding), HTML attribute (quote the attribute and encode), JavaScript (avoid; pass data through `data-` attributes or JSON in `<script type="application/json">`), CSS (avoid), URL (percent-encode the parameter *and* allow-list the scheme, `http`/`https` only, to block `javascript:`).
- When users must supply HTML: sanitize with **DOMPurify** (client) or a maintained server sanitizer, using an allow-list config.
- Filters and blacklists are bypassable (see XSS Filter Evasion). Don't rely on them.

## DOM XSS
- Dangerous sinks: `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`, `eval`, `setTimeout(string)`, `new Function`, `location`/`href` assignment, jQuery `$(html)`/`.html()`.
- Use safe sinks: `textContent`, `setAttribute` on safe attributes, `createElement`.
- Consider **Trusted Types** (`require-trusted-types-for 'script'`) to lock down sinks.
- DOM clobbering: don't rely on global variables resolvable by element `id`/`name`; sanitize user HTML with the DOMPurify `SANITIZE_DOM` option; use `const` and explicit lookups.

## Content Security Policy
- Prefer a **strict CSP** that is nonce- or hash-based:
  `Content-Security-Policy: script-src 'nonce-{random}' 'strict-dynamic'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`
- Avoid `unsafe-inline` and `unsafe-eval`, and wildcard or CDN allow-lists (they are bypassable). The nonce must be fresh per response.
- Roll out with `Content-Security-Policy-Report-Only` plus `report-to`, then enforce. CSP is defense in depth, not an XSS fix.

## CSRF
- Needed for any cookie-authenticated, state-changing request.
- Primary: the framework's **synchronizer token** (or signed double-submit cookie, bound to the session).
- Plus: `SameSite=Lax` or `Strict` cookies; verify `Origin`/`Referer` or **Fetch Metadata** (`Sec-Fetch-Site`) server-side; custom request headers for APIs (e.g. `X-Requested-With`, requires CORS preflight).
- Never change state with GET. Login and logout forms need CSRF protection too.

## Clickjacking
- `Content-Security-Policy: frame-ancestors 'none'` (or `'self'` or a list), plus `X-Frame-Options: DENY` for legacy browsers.

## Security headers baseline
| Header | Value |
|---|---|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` (add `preload` once ready) |
| `Content-Security-Policy` | strict, as above |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` (or `no-referrer`) |
| `Permissions-Policy` | disable unused features, e.g. `camera=(), microphone=(), geolocation=()` |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Resource-Policy` | `same-origin` (or `same-site`) |
| `Cache-Control` | `no-store` on responses with sensitive data |
- Remove `Server`, `X-Powered-By` and version banners. `X-XSS-Protection` is deprecated: set it to `0` or omit it.

## HSTS
- Serve everything over HTTPS, redirect HTTP → HTTPS, then set HSTS. Test with a short `max-age` first; consider preload-list submission.

## CORS
- Allow-list exact origins; **never reflect an arbitrary `Origin`** together with `Access-Control-Allow-Credentials: true`; don't trust `null` as an origin. `*` is fine only for truly public, non-credentialed resources.
- Restrict methods and headers; CORS is not authorization.

## Redirects & forwards
- Avoid user-controlled redirect targets; use IDs mapped to server-side URLs, or an allow-list of destinations; allow only relative paths after validation (beware `//evil.com` and `/\evil.com`).

## HTML5 / browser APIs
- `postMessage`: always specify the target origin; on receipt, verify `event.origin` and validate the data.
- Don't store session tokens or sensitive data in `localStorage` or `sessionStorage` (readable by XSS).
- Sandbox untrusted iframes with `sandbox`; `rel="noopener noreferrer"` on `target=_blank` links (modern defaults help).
- WebSockets: see `api-services.md`.

## XS-Leaks
- Use `SameSite` cookies, Fetch Metadata resource isolation policies, COOP/CORP, and `frame-ancestors`; avoid state-dependent responses (timing, size, status) on cross-site-reachable endpoints.

## Third-party JavaScript & front-end supply chain
- Minimize third-party scripts; self-host where possible; use **Subresource Integrity** (`integrity=` plus `crossorigin`) for CDN assets; restrict with CSP; isolate tags in sandboxed iframes; review and monitor tag-manager changes.
- Micro-frontends: isolate with separate origins or iframes where trust levels differ; share no globals or tokens without a contract.

## Web cache
- Avoid web cache deception and poisoning: make cache keys include all response-affecting inputs; don't cache authenticated responses (`Cache-Control: private, no-store`); normalize paths consistently between the CDN and the origin; don't reflect unkeyed headers.

## Subdomain takeover
- Inventory DNS; remove CNAME/NS records that point to deprovisioned cloud resources *before* (or when) deleting the resource; monitor for dangling records.

## Browser extensions (when building them)
- Minimal permissions and host permissions; a strict CSP in the manifest; never `eval` remote code; validate messages from content scripts; treat page DOM data as untrusted.
