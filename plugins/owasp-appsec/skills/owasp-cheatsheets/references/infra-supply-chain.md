# Infrastructure, CI/CD & software supply chain

Sources: CI CD Security, GitHub Actions Security, Infrastructure as Code Security, Docker Security, NodeJS Docker, Kubernetes Security, Serverless FaaS Security, Software Supply Chain Security, Vulnerable Dependency Management, Dependency Graph SBOM, NPM Security, C-Based Toolchain Hardening, Secure Cloud Architecture, Network Segmentation, Virtual Patching.

## CI/CD pipelines
- Treat the pipeline as production: SSO and MFA for the SCM and CI, least-privilege roles, protected branches with required reviews and status checks, signed commits where feasible, CODEOWNERS for pipeline files.
- Isolated, ephemeral build runners; untrusted (fork) builds never get secrets or write tokens; self-hosted runners are not shared with public repos.
- Secrets: OIDC federation to the cloud (no static keys), scoped per environment, masked; environment protection rules or approvals for production deploys.
- Integrity: pin build tools and actions, reproducible builds where feasible, sign artifacts and generate provenance (SLSA, Sigstore/cosign), verify signatures at deploy.
- Audit-log pipeline changes and runs.

## GitHub Actions specifics
- Set top-level `permissions: {}` or `contents: read`, and grant more per job only as needed.
- **Pin third-party actions to a full commit SHA** (with a version comment); let Dependabot update them.
- Script injection: never interpolate `${{ github.event.issue.title }}`, `head_ref`, PR bodies, etc. directly into `run:`. Pass them through `env:` and quote them as shell variables.
- `pull_request_target` and `workflow_run`: never check out and execute PR head code with secrets or write permissions.
- Use `persist-credentials: false` on checkout when the token isn't needed; restrict `GITHUB_TOKEN` default permissions at the org level; review workflows that use caches across trust levels (cache poisoning).

## Infrastructure as code
- Scan IaC in CI (Checkov, tfsec, Trivy, KICS) and gate on severity; policy as code (OPA/Conftest, Sentinel).
- No secrets in `.tf` files, variables or state; store state remotely, encrypted, with locking and restricted access.
- Pin provider and module versions; review modules from registries.
- Common misconfigurations: public buckets, `0.0.0.0/0` on SSH/RDP/DB ports, unencrypted storage, missing logging, wildcard IAM (`"Action": "*"`), public snapshots.
- Detect drift; changes only through the pipeline.

## Docker
- Minimal base image (distroless, alpine, slim) **pinned by digest**; rebuild regularly for patches; scan images (Trivy, Grype).
- Multi-stage builds; only runtime artifacts in the final image; a `.dockerignore` that excludes `.git`, `.env` and secrets.
- Run as **non-root** (`USER 10001`); no `--privileged`; drop all capabilities and add back only what's needed; `no-new-privileges`; read-only root filesystem with tmpfs for writes; resource limits.
- No secrets in `ENV`, `ARG` or layers; use BuildKit `--mount=type=secret`.
- Never mount `/var/run/docker.sock` into containers; use rootless Docker or Podman where possible; keep the daemon and host patched.
- Node specifics: `npm ci --omit=dev`; `NODE_ENV=production`; run as the `node` user; use a proper init (`dumb-init`/`tini`) for signal handling; graceful shutdown.

## Kubernetes
- Enforce **Pod Security Standards "restricted"** (Pod Security Admission or Kyverno/Gatekeeper): `runAsNonRoot`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault`.
- **NetworkPolicies, default deny** for ingress and egress per namespace.
- RBAC least privilege; no `cluster-admin` for apps; `automountServiceAccountToken: false` unless needed; separate namespaces per team or app.
- Secrets: encryption at rest (KMS provider), or external secrets managers; avoid env vars for highly sensitive secrets (prefer mounted files).
- Resource requests and limits; image admission policies (signed images, approved registries, no `:latest`).
- Secure the control plane: private API endpoint, audit logging, patched versions, protected etcd; workload identity for cloud access.

## Serverless / FaaS
- One function, one least-privilege role; validate event input from every trigger (HTTP, queue, storage, schedule); secrets from a manager, not plain env vars where possible; timeouts and concurrency limits (DoS and denial of wallet); dependency scanning; monitoring and tracing.

## Supply chain & dependencies
- **Inventory**: commit lockfiles; generate an **SBOM** (CycloneDX or SPDX) per build; keep a dependency graph, including transitive dependencies.
- **Scan continuously** (OSV-Scanner, Dependabot, Snyk, Trivy, OWASP Dependency-Check); SLAs for remediation by severity; check reachability to prioritize.
- If no patch exists: upgrade to an alternative, apply a vendor workaround, add a compensating control or virtual patch (WAF rule), or accept the risk with a documented owner and expiry.
- **Choosing dependencies**: maintained, popular, few transitive deps, OpenSSF Scorecard; review new dependencies in PRs.
- **Dependency confusion and typosquatting**: scope internal packages, configure the private registry to take precedence, verify package names.
- Verify signatures and provenance where ecosystems support it (npm provenance, Sigstore, Maven signatures).

## npm specifics
- `npm ci` in CI (honors the lockfile); `npm audit` or an equivalent scanner; consider `ignore-scripts=true` (allow-list packages that need install scripts); enable 2FA for publishing; use `files` in `package.json` to avoid publishing secrets; scoped private packages; minimum release-age policies before adopting new versions.

## C/C++ toolchain hardening
- Compiler and linker flags: `-Wall -Wextra -Werror`, `-D_FORTIFY_SOURCE=3`, `-fstack-protector-strong`, `-fPIE -pie`, `-Wl,-z,relro,-z,now`, `-Wl,-z,noexecstack`, CFI where supported; enable sanitizers (ASan/UBSan) and fuzzing in CI; keep debug builds separate from release.

## Virtual patching
- A temporary WAF, RASP or proxy rule that blocks exploitation of a known vulnerability until the code fix ships: specific to the vulnerability (positive security model), tested for false positives, tracked with an expiry and removed once the fix is deployed.
