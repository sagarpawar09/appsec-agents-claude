#!/usr/bin/env python3
"""PreToolUse guardrail: refuse to write high-confidence hardcoded secrets.

Grounded in the OWASP Secrets Management Cheat Sheet: secrets belong in a
secrets manager or the environment, never in source files.

Only high-confidence token formats are matched, to keep false positives low.
Exit code 2 blocks the tool call, and stderr is shown to Claude so it can
switch to reading the value from an environment variable or secrets manager.
Allow-list a path by adding it (a glob) to OWASP_SECRETS_ALLOWLIST, separated
by ':' (e.g. "**/tests/fixtures/**").
"""
import fnmatch
import json
import os
import re
import sys

PATTERNS = {
    "Private key block": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"),
    "AWS access key ID": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{60,}\b"),
    "GitLab token": re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    "Stripe live secret key": re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "Anthropic API key": re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"),
    "OpenAI API key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{40,}\b"),
    "Connection string with password": re.compile(
        r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s:/@]+:[^\s@/]{6,}@", re.I
    ),
}

PLACEHOLDER = re.compile(r"(?i)example|placeholder|changeme|dummy|your[_-]?|xxxx|<[^>]+>|\$\{")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # never break the session on malformed input

    tool_input = payload.get("tool_input", {}) or {}
    path = tool_input.get("file_path", "") or ""

    allow = [g for g in os.environ.get("OWASP_SECRETS_ALLOWLIST", "").split(":") if g]
    if any(fnmatch.fnmatch(path, g) for g in allow):
        return 0

    chunks = [tool_input.get("content"), tool_input.get("new_string")]
    for edit in tool_input.get("edits", []) or []:
        if isinstance(edit, dict):
            chunks.append(edit.get("new_string"))
    text = "\n".join(c for c in chunks if isinstance(c, str))
    if not text:
        return 0

    hits = []
    for name, rx in PATTERNS.items():
        for m in rx.finditer(text):
            start = text.rfind("\n", 0, m.start()) + 1
            end = text.find("\n", m.end())
            line = text[start:] if end == -1 else text[start:end]
            if PLACEHOLDER.search(line):
                continue
            hits.append(name)
            break

    if hits:
        sys.stderr.write(
            "Blocked by owasp-appsec guardrail: what looks like a hardcoded secret ("
            + ", ".join(sorted(set(hits)))
            + f") in {path or 'file'}.\n"
            "Per the OWASP Secrets Management Cheat Sheet, load secrets from environment variables "
            "or a secrets manager (Vault, AWS/GCP/Azure secret stores) and add any local .env file to .gitignore. "
            "Rewrite the code to read the secret at runtime. If this is a deliberate test fixture, ask the user "
            "to allow-list the path via OWASP_SECRETS_ALLOWLIST.\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
