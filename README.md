# Autonomous Agent plugin for Claude Code

[![Version](https://img.shields.io/badge/version-8.5.1-blue.svg)](https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude/releases/tag/v8.5.1)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](#install)

A Claude Code plugin that adds 36 agents, 27 skills and 41 slash commands for code analysis, PR review, validation and releases. It keeps a local record of what worked on earlier tasks (patterns, quality scores) and uses it to pick skills and agents for the next one.

```bash
/dev:auto "add user authentication"   # plan, implement, test
/dev:release --minor                  # version bump, changelog, tag, release
```

<img width="1464" height="552" alt="Monitoring dashboard" src="https://github.com/user-attachments/assets/a4f84e19-1fa7-4f97-ab3e-9366bb1adaf3" />

*Monitoring dashboard (screenshot from an earlier version).*

## Contents

- [Install](#install)
- [First run](#first-run)
- [Commands](#commands)
- [Agents and skills](#agents-and-skills)
- [Dashboard](#dashboard)
- [Where your data goes](#where-your-data-goes)
- [Development](#development)
- [Docs](#docs)

## Install

You need [Claude Code](https://code.claude.com/docs/en/overview) first.

This repo is its own plugin marketplace. In a Claude Code session:

```text
/plugin marketplace add bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude
/plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Or from your shell, without starting a session:

```bash
claude plugin marketplace add bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude
claude plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Check it worked: run `/plugin` and open the **Installed** tab, or run `claude plugin list` in your shell. The commands show up when you type `/`.

To try a local copy without installing it:

```bash
git clone https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude.git
claude --plugin-dir ./LLM-Autonomous-Agent-Plugin-for-Claude
```

## First run

```bash
/learn:init          # set up the pattern store for this project
/analyze:project     # first full analysis
/monitor:dashboard   # open the dashboard
```

<img width="979" height="177" alt="/learn:init output" src="https://github.com/user-attachments/assets/0a62d1d0-ed11-4b23-a8a1-fbbeb72da739" />

### Run the orchestrator as your main agent (optional)

Installing the plugin doesn't change your main agent. The slash commands hand work to the orchestrator when they need it. If you want every message in a session to go through the orchestrator, start Claude Code with:

```bash
claude --agent autonomous-agent:orchestrator
```

To make that the default, add `"agent": "autonomous-agent:orchestrator"` to your own `~/.claude/settings.json` or the project's `.claude/settings.json`. The orchestrator works autonomously: it plans, delegates and edits files without asking before each step, so turn this on only where you want that.

## Commands

41 command files: 40 commands in 10 categories, plus `/git-release-workflow`, a deprecated alias that points to `/dev:release`.

| Command | What it does |
|---|---|
| `/dev:auto` | Requirement to working code, with tests and validation |
| `/dev:commit` | Stages changes and writes conventional commits |
| `/dev:model-switch` | Switches between Claude and GLM models |
| `/dev:pr-review` | PR review with security scan, coverage check and suggested fixes |
| `/dev:release` | Release workflow for GitHub, GitLab or Bitbucket |
| `/analyze:dependencies` | CVE scan across 11 package managers |
| `/analyze:explain` | Read-only explanation of a task, event or piece of code |
| `/analyze:groups` | How the four agent groups worked together on recent tasks |
| `/analyze:project` | Full project analysis with automatic skill selection |
| `/analyze:quality` | Quality check with auto-fix |
| `/analyze:repository` | Analyzes another GitHub or GitLab repo |
| `/analyze:static` | Runs 40+ linters and merges the results |
| `/validate:all` | Audit of tool use, docs and best practices |
| `/validate:commands` | Checks that all commands are present and discoverable |
| `/validate:fullstack` | Backend, frontend, database and API contract checks |
| `/validate:integrity` | Finds and restores missing plugin components |
| `/validate:patterns` | Health check of the pattern store |
| `/validate:plugin` | Checks a Claude Code plugin against the official guidelines |
| `/validate:web` | Headless browser check for JavaScript errors |
| `/learn:analytics` | Pattern progress and skill effectiveness |
| `/learn:clone` | Learns a feature from another repo to rebuild it here |
| `/learn:history` | Learns from the commit history |
| `/learn:init` | Creates the pattern store |
| `/learn:performance` | Performance metrics and trends |
| `/learn:predict` | Predictions and recommendations from stored patterns |
| `/monitor:dashboard` | Starts the local dashboard |
| `/monitor:groups` | Live view of the four agent groups |
| `/monitor:recommend` | Workflow recommendations from stored patterns |
| `/debug:eval` | Diagnoses performance problems |
| `/debug:gui` | Diagnoses dashboard, CLI or web UI problems |
| `/design:audit` | Design review without changes, flags generic "AI look" patterns |
| `/design:enhance` | Applies typography, layout and motion improvements to a frontend |
| `/workspace:distribution-ready` | Cleans the repo for public release |
| `/workspace:improve` | Suggests improvements to a plugin |
| `/workspace:organize` | Tidies files and reports, checks links |
| `/workspace:reports` | Moves scattered reports into one folder |
| `/workspace:update-about` | Updates the GitHub About text and topics |
| `/workspace:update-readme` | Updates the README to match the project |
| `/research:search-smart` | Web search with a fallback when WebSearch fails |
| `/evolve:transcendent` | Experimental, see below |

Each command has its own file in [`commands/`](commands) with options and examples.

## Agents and skills

The agents are split into four groups that hand work to each other: analysis, then planning, then execution, then validation. Details: [docs/FOUR_TIER_ARCHITECTURE.md](docs/FOUR_TIER_ARCHITECTURE.md).

| Group | Agents |
|---|---|
| 1. Analysis | `code-analyzer`, `security-auditor`, `performance-analytics`, `pr-reviewer`, `learning-engine` |
| 2. Planning | `orchestrator`, `strategic-planner`, `preference-coordinator`, `smart-recommender` |
| 3. Execution | `quality-controller`, `test-engineer`, `frontend-analyzer`, `documentation-generator`, `build-validator`, `git-repository-manager`, `api-contract-validator`, `gui-validator`, `dev-orchestrator`, `version-release-manager`, `workspace-organizer`, `claude-plugin-validator`, `background-task-manager` |
| 4. Validation | `validation-controller`, `post-execution-validator`, `performance-optimizer`, `continuous-improvement` |
| Supporting | `frontend-design-enhancer`, `web-search-smart`, `report-management-organizer` |
| Experimental | `agi-architect`, `autonomous-creativity-engine`, `dimensional-computing-framework`, `global-intelligence-network`, `neural-evolution-engine`, `quantum-computing-integrator`, `transcendent-capabilities-architect` |

The experimental agents are prompt experiments. `/evolve:transcendent` refers to one of them, and the others aren't wired into any command yet. Don't expect them to do what their names suggest.

27 skills, each in [`skills/`](skills): `ast-analyzer`, `autonomous-development`, `claude-plugin-validation`, `code-analysis`, `contextual-pattern-learning`, `decision-frameworks`, `documentation-best-practices`, `frontend-aesthetics`, `fullstack-validation`, `git-automation`, `group-collaboration`, `gui-design-principles`, `integrity-validation`, `model-detection`, `orchestrator-implementation`, `orchestrator-subsystems`, `pattern-learning`, `performance-scaling`, `predictive-skill-loading`, `quality-standards`, `security-patterns`, `testing-strategies`, `transcendent-ai-systems`, `validation-standards`, `web-artifacts-builder`, `web-search-fallback`, `web-validation`.

## Dashboard

```bash
/monitor:dashboard
```

It needs Flask (`pip install flask flask-cors`), runs on http://127.0.0.1:5000 and opens your browser. If 5000 is taken it tries the next free port, or you can pick one with `--port 8080`. Stop it with `Ctrl+C`.

Four tabs: Overview, Quality, Skills, Agents. It refreshes every 30 seconds. If it's empty, run `/learn:init` or `/analyze:quality` first so there's data to show.

More: [docs/UNIFIED_DASHBOARD_GUIDE.md](docs/UNIFIED_DASHBOARD_GUIDE.md).

## Where your data goes

- **Pattern and quality data** stays on your machine, in `.claude-patterns/` in the project where you run the commands. Scripts run without `--dir` use `${CLAUDE_PLUGIN_DATA}` when it is set.
- **The dashboard** listens on `127.0.0.1` by default. `--host 0.0.0.0` opens it to your network, so only use that on a network you trust.
- **Your code** is processed by whatever model Claude Code is using, the same as without the plugin. `/dev:model-switch` can point Claude Code at GLM instead of Claude.
- **Brain MCP** is optional. If you connect it, knowledge from your sessions is stored on that server. See [docs/guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md](docs/guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md).

## Development

```bash
pip install -r requirements.txt
pytest            # 160 tests
ruff check lib/ tests/
python lib/validate-claude-plugin.py
```

Known problems are tracked in [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md). Bug reports and pull requests are welcome. Report security problems privately, see [SECURITY.md](SECURITY.md).

## Docs

- [CHANGELOG.md](CHANGELOG.md): what changed in each version
- [docs/FOUR_TIER_ARCHITECTURE.md](docs/FOUR_TIER_ARCHITECTURE.md): how the agent groups work
- [docs/LEARNING_SYSTEMS.md](docs/LEARNING_SYSTEMS.md): how patterns are stored and reused
- [docs/PR_REVIEW_SYSTEM.md](docs/PR_REVIEW_SYSTEM.md): PR review details
- [docs/APPROACH_AND_METHOD.md](docs/APPROACH_AND_METHOD.md) and [docs/KNOWLEDGE_MANAGEMENT.md](docs/KNOWLEDGE_MANAGEMENT.md): design notes
- [USAGE_GUIDE.md](USAGE_GUIDE.md) and [AGENT_USAGE_GUIDE.md](AGENT_USAGE_GUIDE.md): longer usage guides

## License

MIT, see [LICENSE](LICENSE).
