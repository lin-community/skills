# Lin Agent Skills

Official community collection of [Agent Skills](https://agentskills.io/) for the **Lin** programming language ecosystem—helping AI coding assistants (Antigravity, Claude Code, Codex, Cursor, Gemini CLI, etc.) follow Lin's package publishing, ecosystem curation, and engineering workflows.

## Available Skills

| Skill | Description |
| :--- | :--- |
| [`lin-lang`](skills/lin-lang/SKILL.md) | Practical guide, syntax/pitfall cheat sheet, and live local API lookup workflow for writing, testing, and debugging Lin (`0.19.3+`) code. |
| [`lin-publish`](skills/lin-publish/SKILL.md) | End-to-end workflow for preparing, publishing, and registering Lin packages on [`linlang-dev/packages`](https://github.com/linlang-dev/packages) and submitting or claiming entries in [`lin-community/awesome-lin`](https://github.com/lin-community/awesome-lin). |

## Installation

### Via Skills CLI

```sh
npx skills add lin-community/skills
```

### Manual Installation

Copy the desired skill directory (e.g. `skills/lin-publish`) into your agent's skills directory:

- **Antigravity**: `~/.gemini/antigravity/skills/` or `<workspace>/.agents/skills/`
- **Claude Code**: `~/.claude/skills/` or `<workspace>/.claude/skills/`
- **Codex / Universal**: `~/.agents/skills/` or `<workspace>/.agents/skills/`
- **Cursor**: `~/.cursor/skills/` or `<workspace>/.cursor/skills/`

## Contributing

1. Add new skills under `skills/<skill-name>/SKILL.md` following the Agent Skills format (`name` and `description` YAML frontmatter).
2. Keep instructions concise, actionable, and grounded in actual Lin toolchain behavior.
3. Use UTF-8 (no BOM) with LF (`\n`) line endings.

## License

[Apache-2.0](LICENSE)
