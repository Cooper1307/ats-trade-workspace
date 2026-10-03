# Tool Compatibility Layer

The migrated Skill files are preserved verbatim. Translate their Accio-specific concepts at execution time using this table.

| Accio concept | Cross-IDE behavior |
|---|---|
| Native `Skill(action=read)` | Read the selected local `SKILL.md` with the IDE's file reader or terminal. |
| `<available_skills>` | Use enabled entries in `skills-registry.json`. |
| `read`, `glob`, `grep`, `list` | Use equivalent IDE file/search tools, or safe read-only terminal commands. |
| `write`, `edit` | Use the IDE's file editing tools; inspect existing content first and preserve project conventions. |
| `bash` | Use the target IDE terminal. Check shell, OS, command availability, working directory, and exit code. |
| `ask_user` | Ask one focused clarification in chat or use the IDE's structured question UI if available. |
| `present_files` | Return real workspace paths or use the IDE's artifact/file attachment feature. |
| `sessions_spawn` or SubAgent | Use the IDE's sub-agent/task feature if available; otherwise execute serially in the main agent. |
| `memory_search`, `MEMORY.md`, diary | Use target-workspace memory only if explicitly configured. Do not import original Accio memory. |
| `image_generate`, `image_edit` | Use an equivalent configured image tool. Without one, the image skill may produce a validated prompt and plan only; it must not claim an image was generated. |
| `accio-mcp-cli` | Run only if the executable exists and the target environment is independently authenticated. Otherwise mark remote integration unavailable. |
| Plugin/Connector/Channel/Store | Reinstall and reauthorize in the target platform. Files alone cannot reproduce these capabilities. |
| Permission `allow/ask/deny` | Apply the target IDE's approval model. Default external writes, messaging, publishing, login, and account actions to confirmation. |

## Per-skill portability

| Skill | Portable instruction logic | Local script execution | External capability |
|---|---|---|---|
| `skill-creator` | High | Yes, after dependency checks | Optional evaluation agents/UI may need adaptation |
| `self-improvement` | High | Bash scripts depend on a Bash-compatible shell | Memory locations must be remapped to the target workspace |
| `skill-finder` | Medium | Python installer can run after review | Catalog/network installation flow is platform-specific |
| `accio-mcp-cli` | Medium | No bundled executable | Requires separately installed CLI and fresh authentication |
| `image-prompt-guide` | High for planning/prompts | Mostly instruction/reference based | Actual images require equivalent generation/edit tools |

## Fail-closed rules

- A matching name is not enough; verify the mapped capability accepts the required inputs and produces the required output type.
- Do not substitute a web search for an authenticated connector operation.
- Do not send, publish, delete, purchase, or authorize without the user's explicit request and the target IDE's approval.
- Never make local copies of access tokens to “restore” a connector.
