# AI IDE Integration

## Recommended installation

Copy the entire `AccioWork_MVP` directory into the target workspace, for example:

```text
<target-workspace>/
├─ AGENTS.md                 existing project rules, if any
└─ AccioWork_MVP/
   ├─ AGENTS.portable.md
   ├─ skills-registry.json
   ├─ TOOL-COMPATIBILITY.md
   └─ skills/
```

Do not scatter the five skill directories across the project. Their relative resources must stay intact.

## Root rule block

If the target IDE automatically reads `AGENTS.md`, append this block to the target workspace's existing root `AGENTS.md`. Do not replace existing content.

<!-- ACCIO_PORTABLE_SKILLS:BEGIN -->
## Portable Accio skills

Before a task that may match a reusable workflow, read `AccioWork_MVP/AGENTS.portable.md`. Discover enabled skills from `AccioWork_MVP/skills-registry.json`, then read only the selected `AccioWork_MVP/skills/<skill-name>/SKILL.md` and its required relative resources. Apply `AccioWork_MVP/TOOL-COMPATIBILITY.md` when an Accio-specific path or tool name appears. Existing project and security rules take precedence. Never copy or use credentials, account state, memory, sessions, databases, or connector data from the original Accio installation.
<!-- ACCIO_PORTABLE_SKILLS:END -->

If no root `AGENTS.md` exists, copy `AGENTS.portable.md` to `<target-workspace>/AGENTS.md` and adjust the paths from package-relative to `AccioWork_MVP/...` if the package remains nested.

## IDEs with a proprietary rules directory

Create one small rule file in the IDE's documented project-rules location containing the same root rule block above. Do not copy the complete Skill bodies into multiple IDE rule files; keep `skills/` as the single source of truth.

Because rule filenames and frontmatter change between IDE releases, use the target IDE's current documentation to choose the exact location and syntax. The portable package deliberately does not modify `.cursor/`, `.windsurf/`, `.clinerules/`, `.trae/`, or other vendor directories automatically.

## Manual fallback

For an IDE that does not auto-load project rules, paste this at the start of the session:

```text
Read AccioWork_MVP/AGENTS.portable.md and AccioWork_MVP/skills-registry.json. For my task, select the smallest relevant enabled skill, read its SKILL.md and only its required relative resources, translate Accio-specific tools using TOOL-COMPATIBILITY.md, then execute and verify the task under the workspace's existing rules.
```

## Deterministic context command

The target IDE can ask its terminal to build a context bundle:

```powershell
python AccioWork_MVP\scripts\ide_bridge.py --prompt "创建一个可复用的技能"
```

The command prints:

- the portable rules;
- the selected skill metadata;
- the selected `SKILL.md` body;
- the tool compatibility rules.

This output can be added to the IDE's context when it cannot discover Skill directories itself.

## Acceptance check

The integration is working only when all of the following are true:

1. The IDE can state the five enabled skill IDs from `skills-registry.json`.
2. A request to create or improve a skill selects `skill-creator`.
3. The IDE reads `skills/skill-creator/SKILL.md`, not only its name.
4. Relative resource paths resolve inside the copied package.
5. The IDE reports unavailable Accio-only tools instead of pretending to run them.
6. Project rules remain intact and take precedence.
