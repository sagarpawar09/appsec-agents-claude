# Injection & input handling

Sources: Input Validation, Injection Prevention, Injection Prevention in Java, SQL Injection Prevention, Query Parameterization, NoSQL Security, Database Security, LDAP Injection Prevention, OS Command Injection Defense, XPath Injection Prevention, Server Side Template Injection Prevention, XML External Entity Prevention, XML Security, Deserialization, Path Traversal Prevention, File Upload, Server Side Document and Media Rendering, Prototype Pollution Prevention, Bean Validation.

## Input validation (first layer, not the only one)
- Validate at the trust boundary, **server-side**, with **allow-lists**: type, length, range, format (regex anchored with `^…$` and free of catastrophic backtracking), and enumerated values.
- Syntactic validation (format) plus semantic validation (does the start date come before the end date? does this ID belong to the user?).
- Canonicalize (decode, normalize Unicode) *before* validating; reject rather than "sanitize" where possible.
- Use schema validators (JSON Schema, Pydantic, Bean Validation/Jakarta `@Valid`, Zod, class-validator).
- Validation does **not** make data safe for every sink; still parameterize and encode.

## SQL injection
1. **Parameterized queries / prepared statements** (primary defense).
2. Stored procedures *only* if they don't build dynamic SQL internally.
3. For identifiers that can't be parameterized (table or column names, sort direction): map them through an allow-list.
4. Escaping user input is a last resort only.
- ORMs: avoid raw query APIs with string interpolation (`raw()`, `extra()`, `$queryRawUnsafe`, `createNativeQuery` with concatenation, Sequelize `literal`).
- The DB account has least privilege: no DDL from the application user, separate read and write users, no superuser.

## NoSQL
- Don't pass request objects directly into query filters (MongoDB operator injection such as `{"$ne": null}`); cast to the expected primitive types.
- Disable server-side JavaScript (`$where`, `mapReduce` with user input); enable authentication and TLS; never expose the DB to the internet.

## OS command injection
- Avoid the shell entirely: use library APIs instead of shelling out.
- If you must run a process, use the argument-array form with no shell (`subprocess.run([...], shell=False)`, `ProcessBuilder`, `execFile`), an allow-listed command, and validated arguments. Put `--` before user-supplied arguments to prevent option injection.

## LDAP / XPath
- LDAP: escape DN and filter values with library functions; prefer framework query builders; bind with a least-privilege account.
- XPath: use parameterized XPath (variable resolvers) or precompiled expressions.

## Server-side template injection
- Never render user input *as a template*; pass it as data into fixed templates.
- Use logic-less or sandboxed template engines where users must author templates; keep engines patched.

## XML (XXE and related)
- **Disable DTDs and external entities** in every parser (`disallow-doctype-decl`, `FEATURE_SECURE_PROCESSING`; Python `defusedxml`; .NET `DtdProcessing.Prohibit`).
- Limit entity expansion (billion laughs), document size and depth; validate against a local schema.

## Deserialization
- Never deserialize untrusted data with native object serializers (Java `ObjectInputStream`, .NET `BinaryFormatter`, Python `pickle`, PHP `unserialize`, Ruby `Marshal`, YAML full loaders).
- Use data-only formats (JSON) with schema validation. If native deserialization is unavoidable: class allow-lists (Java `ObjectInputFilter`), integrity signatures (HMAC), and isolation.
- Jackson: no default typing or polymorphic `@JsonTypeInfo` with `Id.CLASS` on untrusted input. YAML: `safe_load`.

## Path traversal
- Don't build file paths from user input; map IDs to server-chosen paths.
- If unavoidable: canonicalize (`realpath`), then verify the result is inside the allowed base directory; reject `..`, absolute paths, NUL bytes and encoded variants.
- Run with least filesystem privilege; chroot or containers.

## File upload
- Allow-list extensions **and** validate content type by magic bytes (don't trust `Content-Type`).
- Rename to server-generated names; store outside the web root, ideally in object storage on a separate domain; set `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`.
- Enforce size limits (per file and per request) and decompression limits (zip bombs); check archives for path traversal (zip slip).
- Malware-scan if files are shared; rewrite or sanitize images and documents (CDR) where feasible; require authentication and CSRF protection on upload.

## Server-side document and media rendering
- Rendering HTML to PDF, SVG, images, Office files or video with headless browsers or ImageMagick, Ghostscript or ffmpeg is a large attack surface: sandbox it (separate container, no network egress, a timeout, resource limits), disable remote resources and JavaScript where possible, and restrict ImageMagick policies to the formats you need.

## Prototype pollution (JavaScript)
- Reject the keys `__proto__`, `constructor` and `prototype` in merges and deep-set operations; use `Object.create(null)` or `Map` for user-keyed maps; freeze prototypes where feasible (`Object.freeze(Object.prototype)` in hardened apps); validate JSON against a schema with no additional properties; keep merge libraries patched.
