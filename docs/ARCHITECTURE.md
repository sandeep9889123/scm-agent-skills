# Architecture

## Layers

```mermaid
flowchart TB
  U[Person: planner, buyer, analyst] --> H[AI tool: Claude, ChatGPT, Codex, Gemini CLI, Cursor, Copilot]
  H --> C[Commands: workflow wrappers]
  H --> A[Agents: specialists and verifier]
  C --> S[Skills: SKILL.md method, rules, gates]
  A --> S
  S --> SC[Scripts: deterministic Python]
  S --> T[Templates, checklists, prompt cards]
  H --> M[Local MCP connector: 30 read-only tools]
  M --> SC2[Same calculations, synced copies]
  M --> D[(CSV data: sample or your exports)]
  S -. drafts with STATUS: PENDING HUMAN APPROVAL .-> U
```

1. **Skills** carry the knowledge: method, formulas, gates, labels. They follow the open Agent Skills format, so one folder works in every tool that supports it. Progressive disclosure keeps context small: tools read only the name and description until a task matches.
2. **Scripts** make numbers deterministic. The same file runs from the command line, inside a code-executing AI, or behind the connector.
3. **Commands** chain skills into workflows with explicit gates.
4. **Agents** are role definitions for a supervisor-with-specialists pattern plus an independent verifier.
5. **The connector** exposes data and calculations over MCP, the open protocol supported by Claude, ChatGPT developer mode, Codex, Gemini CLI, Cursor and Copilot. It is read-only.

## Standards used

| Standard | Used for | Why |
|---|---|---|
| Agent Skills (`SKILL.md`) | Skills | Same folder works across Claude, Codex, ChatGPT, Gemini CLI, Copilot and Cursor |
| Model Context Protocol | Connector | One server for every MCP client |
| `AGENTS.md` | Repository guidance | Read by most coding agents; `CLAUDE.md` and `GEMINI.md` point to it |
| Claude and Codex plugin marketplaces | Distribution | One-command install where supported |

## Control tower (multi-agent)

`/scm-control-tower` applies the supervisor-with-specialists architecture (AP4 in [AI_PATTERNS.md](AI_PATTERNS.md)):

```mermaid
flowchart LR
  SUP[Supervisor: the command] --> DP[demand-planner]
  SUP --> LCT[logistics-control-tower]
  SUP --> WOA[warehouse-ops-analyst]
  SUP --> SRA[supplier-risk-analyst]
  SUP --> PA[procurement-analyst]
  DP --> V[scm-verifier]
  LCT --> V
  WOA --> V
  SRA --> V
  PA --> V
  V --> OUT[Ranked exception list with owners and approvers]
  OUT --> P[People approve and act]
```

- Each specialist uses only its plugin's skills and read-only tools.
- Hand-offs use a fixed format: findings with labels, numbers with sources, drafted actions with approvers, unknowns, confidence.
- The verifier recomputes key numbers, fails any output that claims an executed action, and reports defects instead of fixing them silently.
- In Claude Code the agents run as subagents. In other tools, run the roles in sequence (or in separate chats or projects) and paste each hand-off to the next.

## Why scripts are copied into the connector

Plugins install from git sub-folders, so the connector cannot import from sibling plugins at runtime. `tools/sync_calc.py` copies each skill script into `scm-connectors/server/calc/`; `validate_plugins.py` fails if a copy differs from its source. Skill scripts stay the single source of truth.

## Why evals cannot drift

Each computation case stores the script command and the JSON paths of the expected numbers. The validator re-runs the script and compares values, so a script change that alters a result fails the build until the case is regenerated on purpose.
