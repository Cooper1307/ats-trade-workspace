---
name: ai-assistant-workspace
description: >-
  Configure and maintain a portable local AI-assistant workspace across model
  gateways, coding agents, Git-backed Markdown memory, skills, hooks, and
  recovery plans. Use whenever the user asks to unify coding-agent providers,
  install or configure Magpie, initialize ai-memory, share project rules across
  Claude Code/Codex/Gemini/OpenCode/CodeBuddy, store API keys safely, back up
  agent configuration, migrate to another computer, or compare GitHub memory
  projects. Never expose, collect, or commit secret values.
---

# Portable AI assistant workspace

Use this workflow for a local Windows workspace. The goal is a reproducible,
least-privilege setup that remains useful if the user changes IDE, model vendor,
or computer.

## 1. Establish scope before changing files

- Read the repository entry point (`AGENTS.md`, then the existing rules and
  skills index) before writing anything.
- Inspect Git status and preserve unrelated user changes. Never use
  `git add -A`, reset, checkout, force-push, or broad file rewrites.
- Treat API keys, OAuth files, bearer tokens, cookies, private prompts,
  customer data, and raw source materials as secrets or sensitive data.
- Prefer one canonical project rules file plus small adapter files. Do not
  copy the same policy into every agent's private directory.

## 2. Model gateway baseline (Magpie)

- Install the official Windows release and verify its published SHA-256 before
  running it.
- Keep the gateway local and loopback-only unless the user explicitly asks for
  LAN access and accepts the additional authentication/firewall work.
- Start with subscription-account discovery disabled. Enable it only after the
  user explicitly authorizes reading the relevant agent login files/keychain.
- Add providers interactively or through a secret-safe input path. Never put a
  real key in Markdown, Git, shell history, command-line arguments, screenshots,
  or an example file.
- Configure only the named agents. Restart each agent after its config changes.
- Make a named profile after a verified configuration, but do not treat a
  profile as a complete disaster-recovery backup.
- Before enabling routing groups, test one provider and one agent first. Use
  explicit fallback order and a client-specific gateway key when sharing the
  gateway with another local user or process.
- Turn on privacy masking after validating the provider path. Confirm that the
  local gateway remains on `127.0.0.1` and that the proxy bypasses loopback.

## 3. Long-term memory baseline (ai-memory)

- Install the checksum-verified native Windows binary as a per-user program.
- Run `setup --plan` first. Apply only the agents the user selected.
- Keep the server on `127.0.0.1` with bearer authentication. Do not expose it
  to LAN/WAN until HTTPS, host allowlists, token rotation, and access rules are
  reviewed.
- Create a repository-owned `.ai-memory.toml` with explicit `workspace` and
  `project` names. Keep it ASCII, reviewable, and secret-free.
- Use Git-backed Markdown as the source of truth. Treat SQLite and embeddings
  as derived indexes that can be rebuilt.
- Keep LLM and embedding providers disabled by default. Enable them only after
  the user approves a provider, budget, data boundary, and key storage path.
- For sensitive business repositories, disable cross-project profile
  contribution and consumption unless the user explicitly opts in.
- Use capture exclusions for raw/private material, but explain that shell
  command filtering is best-effort; it is not a substitute for data handling.

## 4. Secrets, permissions, and recovery

- Store provider keys in the application's documented local secret store or
  an OS/user-scoped secret store. Do not use `setx` for long-lived keys unless
  the user specifically accepts plaintext user-environment exposure.
- Keep service tokens and API keys separate. Rotate them independently.
- Restrict files to the current user where the platform supports ACLs. Never
  send a token to a remote Git repository, cloud drive, chat, or issue tracker.
- Maintain two backup classes:
  1. **Safe configuration backup**: rules, skills, markers, provider names,
     model names, routing policy, and redacted paths; no keys.
  2. **Encrypted credential backup**: application-native encrypted backup or
     an OS password manager export, stored separately and only when the user
     has a recovery plan.
- Test restore on a second directory or test account before relying on it.
- After restore, rotate any credential that may have been copied through an
  untrusted location.
- For ai-memory, back up the Markdown wiki and the required database snapshot
  separately when full session state matters. A Markdown-only rebuild does not
  restore database-only sessions, users, tokens, or audit rows.

## 5. Verification checklist

Report concrete evidence for each item:

- executable path and checksum verified;
- gateway bind address and health check;
- subscription discovery state;
- selected agents and generated backup files;
- ai-memory version, data directory, auth posture, capture mode, and doctor
  result;
- repository marker and resolved `(workspace, project)`;
- whether LLM/embedding providers are disabled;
- backup/restore commands prepared and tested or explicitly not tested.

Never report a key as configured unless a tool result confirms the write. Never
claim Baidu Netdisk upload without a real upload receipt from an authorized
Baidu tool. If upload is unavailable, prepare a sanitized local bundle and give
manual upload steps instead.
