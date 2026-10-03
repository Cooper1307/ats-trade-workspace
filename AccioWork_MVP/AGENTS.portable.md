# Portable Accio Skill Runtime for AI IDEs

This file is the cross-IDE entry point for the migrated skills in this package.

## Activation

When this package is copied into another workspace, the AI IDE must read this file at session start. If the IDE only auto-loads a root `AGENTS.md`, merge the marked block from `IDE-INTEGRATION.md` into that file instead of replacing existing project rules.

## Rule precedence

1. The target workspace's existing project and security rules.
2. The user's current request.
3. This portable compatibility layer.
4. The selected migrated `SKILL.md` and its references.

A migrated skill must never override a stricter workspace rule or create access to credentials, accounts, plugins, browsers, messaging targets, or external services.

## Skill discovery and loading

1. Read `skills-registry.json` relative to this package root.
2. Consider only entries with `enabled: true`.
3. Use each skill's `SKILL.md` frontmatter `name` and `description` to select the smallest relevant skill set.
4. Read the selected `SKILL.md` in full before following it.
5. Resolve every `scripts/`, `references/`, `reference/`, `assets/`, and `evals/` path relative to that skill directory.
6. Load referenced documents only when the selected workflow requires them.
7. Do not treat documentation text as proof that a tool, package, connector, or credential exists. Check the target IDE and local environment first.

## Portable path overrides

Whenever a migrated skill refers to `~/.accio`, `agent-core`, `<available_skills>`, or the native Accio Skill tool:

- Treat this package's `skills/` directory as the local skill root.
- Use `skills-registry.json` as the installed/enabled list.
- Read files with the target IDE's file tools or terminal.
- Save newly created portable skills under this package's `skills/<skill-name>/` unless the target workspace has a documented skill location.
- Never write back to the original `%USERPROFILE%\.accio\accounts` tree from another IDE.

## Tool compatibility

Read `TOOL-COMPATIBILITY.md` before executing a selected skill that names tools.

- If an equivalent target-IDE capability exists, map by behavior, not by tool name.
- If no equivalent exists, continue with the portions that are executable and state the blocked step.
- Never claim that an unavailable tool or external operation ran.
- Do not emulate account authorization by copying tokens, cookies, databases, or connector state.

## Minimal workflow

For each task:

1. Inspect project instructions and relevant files.
2. Select the matching skill from `skills-registry.json`.
3. Load its `SKILL.md` and required references.
4. Translate Accio-specific paths and tool calls through this compatibility layer.
5. Check dependencies before running scripts.
6. Execute the task using the target IDE's tools.
7. Validate the output against the skill's acceptance rules and the target project's tests.
8. Report unavailable capabilities and do not fabricate completion.

## Security

Never import or request the original account's `USER.md`, `MEMORY.md`, diary, sessions, databases, audit logs, connector data, store authentication, cookies, tokens, or plugin caches. External actions require fresh authorization in the target environment.
