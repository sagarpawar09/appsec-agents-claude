# Language & framework pitfalls

Sources: Java Security, Injection Prevention in Java, Bean Validation, JAAS, DotNet Security, Nodejs Security, JavaScript and TypeScript Security, React Security, Nextjs Security, Django Security, Django REST Framework, FastAPI Security, Ruby on Rails, Laravel, Symfony, PHP Configuration, Mobile Application Security, C-Based Toolchain Hardening. Fetch the sheet for depth.

## Java / Spring
- SQL: `PreparedStatement`, JPA named parameters; never concatenate into `createQuery`/`createNativeQuery`. Spring Data `@Query` with parameters.
- XML: disable DTDs on `DocumentBuilderFactory`, `SAXParserFactory`, `XMLInputFactory` and `TransformerFactory`.
- Deserialization: avoid `ObjectInputStream` on untrusted data; use `ObjectInputFilter`; Jackson without default typing.
- Spring Security: keep CSRF enabled for browser apps; `authorizeHttpRequests` with `anyRequest().authenticated()`; method security (`@PreAuthorize`) for object checks; don't expose Actuator endpoints publicly (`/actuator/env`, `/heapdump`).
- Validation: Bean Validation (`@Valid`, `@NotNull`, `@Size`, `@Pattern`) on DTOs, not entities.
- Logging: avoid Log4Shell-class issues (patched libraries; don't log untrusted data with lookups enabled).

## .NET
- EF Core: LINQ or `FromSqlInterpolated` (parameterized); never `FromSqlRaw` with concatenation.
- Anti-forgery tokens (`[ValidateAntiForgeryToken]`, or auto-validation globally); Razor encodes by default, so avoid `Html.Raw`.
- Never `BinaryFormatter` (obsolete and insecure); use `System.Text.Json`.
- Identity: password hasher defaults are fine, lockout enabled; Data Protection API for keys; `[Authorize]` globally plus a fallback policy that requires authenticated users.
- `customErrors`/`UseExceptionHandler` in production; HSTS and HTTPS redirection middleware.

## Node.js / JavaScript / TypeScript
- Avoid `eval`, `new Function`, `vm` for untrusted code (`vm` is not a sandbox); `child_process.exec` with user input → use `execFile` with an argument array.
- `helmet` for headers; `express-rate-limit`; body size limits (`express.json({limit})`); disable `x-powered-by`.
- Prototype pollution in merge and deep-set utilities; validate with a schema (zod/ajv with `additionalProperties: false`).
- ReDoS: avoid nested quantifiers on user input; use `re2` for user-supplied patterns.
- Don't block the event loop (large JSON or sync crypto); set timeouts. Run `npm audit` / OSV.
- TypeScript types are erased at runtime: still validate external data at runtime.

## React / Next.js
- React escapes by default; risks are `dangerouslySetInnerHTML` (sanitize with DOMPurify), `href`/`src` with `javascript:` URLs (validate the scheme), injecting refs into the DOM, and server-rendered state embedded without serialization escaping (use `serialize-javascript`).
- Next.js: Server Actions and Route Handlers are public endpoints, so authenticate, authorize and validate each one; check auth in the data layer, not only in middleware; never pass secrets to client components (`NEXT_PUBLIC_*` is public); configure CSP with nonces via middleware; restrict `images.remotePatterns` (SSRF/abuse); keep Next.js patched (middleware-bypass CVEs have occurred).

## Python: Django / DRF / FastAPI
- Django: `DEBUG=False`; `SECRET_KEY` from the environment; `ALLOWED_HOSTS`; `SECURE_*` settings (HSTS, SSL redirect, secure cookies); CSRF middleware on; ORM rather than `raw()`/`extra()` with formatting; templates autoescape, so avoid `|safe`/`mark_safe` on user data; run `manage.py check --deploy`.
- DRF: set `DEFAULT_PERMISSION_CLASSES` to `IsAuthenticated` (deny by default); object permissions (`has_object_permission`) and scoped querysets (`get_queryset` filtered by user); serializers with explicit `fields` (never `__all__` for writable models); `read_only_fields` for sensitive fields; throttling classes.
- FastAPI: Pydantic models with `extra="forbid"` and constrained types; `Depends` for auth on every router; CORS middleware with explicit origins; disable `/docs` and `/openapi.json` publicly if not needed; async-safe DB sessions; size limits at the proxy.
- General Python: no `pickle`, `yaml.load`, `eval` or `exec` on untrusted input; `subprocess` with lists and `shell=False`; `defusedxml`; `secrets` for tokens.

## Ruby on Rails
- Strong parameters; ActiveRecord with placeholders (`where("name = ?", x)`), never string interpolation; ERB escapes by default, so avoid `html_safe`/`raw`; `protect_from_forgery`; `config.force_ssl = true`; avoid `send`/`constantize` with user input; `Marshal.load` and YAML unsafe loading are dangerous; Brakeman in CI.

## PHP / Laravel / Symfony
- PHP config: `display_errors=Off`, `expose_php=Off`, `allow_url_include=Off`, `allow_url_fopen` off if unused, `open_basedir`, `disable_functions` for `exec`/`shell_exec`/`system`/`passthru`; secure session cookie settings (`session.cookie_httponly`, `_secure`, `_samesite`, `use_strict_mode`).
- PDO with prepared statements; no `unserialize` on user data (use `json_decode`); no `extract($_REQUEST)`.
- Laravel: `APP_DEBUG=false`; mass assignment via `$fillable` (avoid `$guarded = []`); Blade `{{ }}`, not `{!! !!}`; CSRF middleware; policies and gates for authorization; keep `APP_KEY` secret.
- Symfony: security voters for authorization; Twig autoescape; CSRF tokens in forms; Doctrine parameter binding; `APP_ENV=prod`; never expose the profiler in production.

## Mobile
- Store secrets in Keychain or Android Keystore, never in plain SharedPreferences or files or hardcoded in the binary; TLS everywhere with platform trust (pinning only with backup pins); validate deep links and intents; disable debug and backups for sensitive data; obfuscation and root/jailbreak detection as defense in depth only; all security decisions server-side. See OWASP MASVS/MASTG.
