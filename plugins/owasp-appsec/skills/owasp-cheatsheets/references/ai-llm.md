# AI, LLM & agent security

Sources: LLM Prompt Injection Prevention, AI Agent Security, MCP Security, RAG Security, Secure AI Model Ops, Secure Coding with AI, Verifying Third Party Agent Execution Evidence, AI-Powered Advertising Systems Security, AML Sanctions AI Agent Payments.

## Core stance
- **Prompt injection is not fully preventable.** Design so a fully compromised model cannot exceed the permissions of the user it acts for, cannot exfiltrate data, and cannot take irreversible actions without confirmation.
- Treat every non-system input as untrusted: user messages, retrieved documents, web pages, emails, tool outputs, file contents, image text, other agents' messages.
- Treat **model output as untrusted input** to whatever consumes it.

## Prompt injection defenses (layered)
1. Separate instructions from data: system prompts in the system role; untrusted content in clearly delimited or structured fields; never concatenate untrusted text into system instructions.
2. Input screening: classifiers or heuristics for injection patterns and encoded payloads (base64, Unicode tricks, hidden text); length limits. These are signals, not guarantees.
3. Output validation: enforce structured output (JSON schema); validate and allow-list values; check for leaked system prompt or secrets; encode for the sink (HTML → escape, SQL → parameterize, shell → never).
4. Privilege control: least-privilege tools; authorization enforced in the tool backend using the *end user's* identity; never let the prompt decide authorization.
5. Human in the loop for high-impact actions (sending messages, payments, deletes, code execution, permission changes), showing the exact action.
6. Monitoring: log prompts, retrieved sources, tool calls and outputs (with redaction); alert on anomalies; red-team regularly.

## AI agents
- Inventory every tool an agent can call; minimize them. Scope credentials per tool and per user session; use short-lived tokens.
- Allow-list tool arguments (domains for HTTP, paths for files, tables for DB); sandbox code execution (container, no network or egress allow-list, resource limits).
- Limit autonomy: step and iteration caps, cost and rate budgets, timeouts, kill switch.
- Guard against data exfiltration channels: markdown image or URL rendering, outbound HTTP, email; restrict outbound destinations.
- Memory and state: validate before persisting; isolate per user and tenant; expire it; protect it against poisoning.
- Multi-agent: authenticate inter-agent messages; don't let one agent's output carry elevated authority into another; verify third-party agent claims with execution evidence (signed logs or attestations) rather than trusting self-reports.

## MCP (Model Context Protocol)
- Only install trusted, pinned and verified MCP servers; review their tool descriptions, which can contain hidden instructions (tool poisoning), and re-review on updates (rug pulls).
- Least-privilege, per-server scoped credentials; **no token passthrough** (servers must validate that tokens were issued *for them*, checking the audience); OAuth with PKCE for remote servers.
- Run local servers sandboxed with minimal filesystem and network access; validate all tool inputs server-side; rate limit.
- Clients: show users which tool is called with what arguments; require confirmation for sensitive tools; isolate servers from each other (prevent cross-server tool shadowing).
- Log tool invocations for audit.

## RAG
- **Access control at retrieval time**: filter documents by the requesting user's permissions (document-level ACLs in the vector store metadata); never rely on the LLM to withhold content.
- Tenant isolation in indexes (separate namespaces or collections, or mandatory filters).
- Ingestion hygiene: validate sources, strip hidden or injected instructions where feasible, track provenance, prevent poisoning (who can add documents?), and scan for secrets and PII before indexing.
- Cite sources in answers; embeddings can leak data, so protect vector stores like the source data; apply retention and deletion to embeddings too.

## Secure AI model ops
- Model supply chain: obtain models from trusted sources, verify hashes and signatures; prefer `safetensors` over pickle-based formats (arbitrary code execution); scan model files.
- Protect training data and pipelines (poisoning, integrity, access control); version datasets and models; generate a model card or AI BOM.
- Inference endpoints: authentication, rate limits (model extraction, denial of wallet), input size limits, output filtering, monitoring for drift and abuse.
- Secrets and PII are kept out of training data and prompts; define data retention with model providers.

## Secure coding with AI assistants
- Treat AI-generated code as untrusted contributions: same review, SAST/SCA and tests as human code.
- Watch for hallucinated packages (slopsquatting): verify every suggested dependency exists and is the intended one.
- Don't paste secrets or proprietary sensitive data into assistants without an approved data agreement; configure assistant permissions (file and command access) with least privilege; review agent-made changes to CI, auth and infrastructure files with extra care.

## Domain-specific (AI payments / advertising)
- Agentic payments: strong user authorization and transaction signing per payment, spend limits, sanctions and AML screening, auditable decision logs, and human escalation for anomalies.
- AI advertising: protect targeting data privacy, prevent ad-content injection into LLM contexts, detect fraud and manipulation of bidding or recommendation models.
