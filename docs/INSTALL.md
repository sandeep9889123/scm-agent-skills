# Install and use

The skill folders are the product. Every packaging route below delivers the same `SKILL.md` folders; pick the one that matches your tool. Tool menus and folder conventions change between versions, so if a step does not match what you see, check that tool's current documentation for "skills" or "MCP".

The repository is private until you make it public. Private installs need your GitHub credentials available to the tool (for example `gh auth login` or a git credential helper).

| You use | Skills | Commands | Agents | Connector |
|---|---|---|---|---|
| Claude Code | Plugin marketplace | Slash commands | Subagents | Plugin `.mcp.json` (stdio) |
| Claude Desktop | Skill upload or installer | Paste command file | Paste agent file | `claude_desktop_config.json` (stdio) |
| Claude on the web | Skill zip upload where your plan offers Skills | Paste | Paste | Custom connector over HTTPS (tunnel) |
| Codex CLI and IDE | `.agents/skills` (repo or user) or plugin marketplace | Paste or prompts | Paste | `~/.codex/config.toml` (stdio) |
| ChatGPT | Skills where your plan offers them, or Project knowledge | Paste | Paste | Developer mode app over HTTPS (tunnel) |
| Gemini CLI | `~/.gemini/skills` or `.agents/skills` | TOML commands via installer | Paste | `~/.gemini/settings.json` (stdio) |
| Cursor | `.cursor/skills`, `.agents/skills` or `~/.agents/skills` | Paste | Paste | `.cursor/mcp.json` (stdio) |
| GitHub Copilot (CLI, VS Code agent mode) | `.github/skills` or `~/.copilot/skills` | Paste | Paste | `.vscode/mcp.json` (stdio) |
| Any other LLM | Paste SKILL.md | Paste | Paste | Paste CSV data |

## 1. Get the files

```bash
git clone https://github.com/sandeep9889123/scm-agent-skills
cd scm-agent-skills
python tools/package_skills.py      # optional: builds dist/skills/*.zip and dist/scm-agent-skills-knowledge.zip
```

## 2. Claude Code

```
/plugin marketplace add sandeep9889123/scm-agent-skills
/plugin install scm-planning@scm-agent-skills
/plugin install scm-procurement@scm-agent-skills
/plugin install scm-logistics@scm-agent-skills
/plugin install scm-warehousing@scm-agent-skills
/plugin install scm-risk-intelligence@scm-agent-skills
/plugin install scm-ai-ops@scm-agent-skills
/plugin install scm-connectors@scm-agent-skills
```

Then run `/mcp` to see the `scm-agent-skills` server, and try `/freight-audit` or ask "use the spend-analysis skill on this file". The connector needs `pip install "mcp"` once; on Windows edit the plugin `.mcp.json` to use `python` instead of `python3`.

Without the marketplace: `python tools/install_skills.py --target claude --with-commands --with-agents`.

## 3. Claude Desktop and Claude on the web

- **Skills**: upload a zip from `dist/skills/` in Settings where your plan offers custom Skills, or run the installer with `--target claude`.
- **Connector (Desktop)**: merge `scm-connectors/config-examples/claude_desktop_config.json` into your config (macOS `~/Library/Application Support/Claude/claude_desktop_config.json`, Windows `%APPDATA%\Claude\claude_desktop_config.json`), set absolute paths, restart.
- **Connector (web)**: run the HTTP mode behind a tunnel (section 6) and add the HTTPS URL as a custom connector.

## 4. Codex

- Inside the cloned repository, `python tools/install_skills.py --target agents --scope project` creates `.agents/skills`, which Codex scans from the working directory up to the repository root.
- For all projects: `python tools/install_skills.py --target agents` (user folder `~/.agents/skills`); older Codex versions read `~/.codex/skills` (`--target codex`).
- Plugins: the Codex marketplace file is `.agents/plugins/marketplace.json`; add this repository as a marketplace following the Codex plugin docs.
- Connector: merge `scm-connectors/config-examples/codex-config.toml` into `~/.codex/config.toml`.

Invoke a skill explicitly with `$skill-name` or let Codex choose by description.

## 5. Gemini CLI, Cursor and GitHub Copilot

```bash
python tools/install_skills.py --target gemini --with-commands   # skills to ~/.gemini/skills, commands as TOML
python tools/install_skills.py --target cursor                    # ~/.cursor/skills
python tools/install_skills.py --target copilot                   # ~/.copilot/skills
python tools/install_skills.py --target copilot --scope project --project-dir ../my-repo   # .github/skills
```

Gemini CLI can also link folders directly: `gemini skills link scm-procurement/skills` (repeat per plugin). Connector configs are in `scm-connectors/config-examples/`.

## 6. ChatGPT

Choose one or combine them:

1. **Skills** (where your ChatGPT plan offers them): add skill folders or zips from `dist/skills/`.
2. **Project or Custom GPT**: upload `dist/scm-agent-skills-knowledge.zip` contents as knowledge and paste [chatgpt/PROJECT_INSTRUCTIONS.md](chatgpt/PROJECT_INSTRUCTIONS.md) as instructions.
3. **Connector** (developer mode, remote HTTPS only):
   ```bash
   pip install "mcp"
   cloudflared tunnel --url http://127.0.0.1:8765          # free quick tunnel; note the https://<name>.trycloudflare.com URL
   python scm-connectors/server/scm_mcp_server.py --http --port 8765 --allow-host <name>.trycloudflare.com
   ```
   In ChatGPT open Settings, Apps and Connectors, Advanced settings, turn on Developer mode, then create an app with `https://<name>.trycloudflare.com/mcp`. Plus and Pro plans currently get read and fetch access only; this connector is read-only. Stop the tunnel when done and never tunnel real company data without IT security approval.

## 7. Any other LLM

Paste a `SKILL.md`, then your data. For a workflow, paste the command file too. The prompt cards in [PROMPT_LIBRARY.md](PROMPT_LIBRARY.md) already include the governance rules line.

## 8. Your own data

Export CSVs that follow the contracts (`python scm-connectors/skills/scm-connector-setup/scripts/validate_data_contract.py --list`), validate them, then either pass them to scripts with `--input` or point the connector at the folder with `SCM_DATA_DIR`. See the `scm-connector-setup` skill.

## Updating

`git pull`, then re-run the installer (or install with `--link` once so updates follow automatically on macOS and Linux). In Claude Code, update the marketplace from the `/plugin` menu.
