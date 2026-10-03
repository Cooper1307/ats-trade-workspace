# Portable Bootstrap

1. Read `IDENTITY.md`, `AGENTS.md`, and `SOUL.md` from this directory.
2. Read `../skills-registry.json` and resolve every skill path relative to the MVP root.
3. Load only enabled skills whose `SKILL.md` passes frontmatter validation.
4. Select a skill from its `name` and `description`; load its body and only the referenced resources needed for the current task.
5. Treat scripts as untrusted local code until dependencies, paths, and permissions are checked.
6. Reauthorize plugins, connectors, browsers, messaging targets, and external accounts in the destination environment.
7. Never infer that copied configuration grants access to the original account, memory, store, or services.
