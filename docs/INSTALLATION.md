# Installation Guide

You need [Claude Code](https://code.claude.com/docs/en/overview). The plugin repository is also its own plugin marketplace.

## Install from GitHub (recommended)

In a Claude Code session:

```text
/plugin marketplace add bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude
/plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Or from your shell:

```bash
claude plugin marketplace add bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude
claude plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

## Install without GitHub access

On a machine with internet access, download `Source code (zip)` from the [latest release](https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude/releases/latest). Copy the zip to the machine without access, extract it, and add the extracted folder as a marketplace:

```bash
claude plugin marketplace add ./LLM-Autonomous-Agent-Plugin-for-Claude-8.5.1
claude plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

The plugin is read from that folder, so keep it where it is.

## Try it without installing

Load the plugin for one session only, from a clone, a folder or a .zip:

```bash
git clone https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude.git
claude --plugin-dir ./LLM-Autonomous-Agent-Plugin-for-Claude
```

This is also the easiest way to test changes when you work on the plugin.

## Check that it worked

```bash
claude plugin list
```

You should see `autonomous-agent@llm-autonomous-agent-plugin-for-claude` with the current version and `Status: enabled`. In a session, `/plugin` shows it under **Installed**, and typing `/learn:` lists the learning commands.

## First steps in a project

```text
/learn:init          # creates the pattern store for this project
/analyze:project     # first full analysis
/learn:analytics     # what the plugin has learned so far
```

If a short name like `/learn:init` doesn't work, for example because another plugin has a command with the same name, type `/autonomous-agent:` and pick the command from the list.

Installing the plugin does not change your main agent. To route every message through the orchestrator, see [Run the orchestrator as your main agent](../README.md#run-the-orchestrator-as-your-main-agent-optional).

## Requirements

- **Claude Code**, on Windows, macOS or Linux.
- **Python 3.10 or newer** (the version CI tests) for the commands that run scripts from `lib/`, such as `/learn:analytics`, `/monitor:recommend` and `/monitor:dashboard`. Agents and skills that only give instructions work without Python.
- **Flask** for the dashboard only: `pip install flask flask-cors`.
- **PyYAML** for the plugin validators: `pip install pyyaml`.

On Windows, `python3` is often a Microsoft Store placeholder. The `bin/` wrappers detect this and use `python` instead.

## Where data is stored

Pattern and quality data stays on your machine. The commands keep it in `.claude-patterns/` in the project you run them in, so each project learns separately. Scripts run without a directory option, such as the `bin/` wrappers, use `${CLAUDE_PLUGIN_DATA}` when Claude Code sets it and `.claude-patterns/` in the current directory otherwise; pass `--dir .claude-patterns` to read a project's data.

## Update

```bash
claude plugin marketplace update llm-autonomous-agent-plugin-for-claude
claude plugin update autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Restart Claude Code afterwards. Before updating across versions, read the [Upgrade Guide](../UPGRADE_GUIDE.md).

## Uninstall

```bash
claude plugin uninstall autonomous-agent@llm-autonomous-agent-plugin-for-claude
claude plugin marketplace remove llm-autonomous-agent-plugin-for-claude
```

Uninstalling doesn't touch the `.claude-patterns/` folders in your projects. Delete them if you also want to remove what the plugin learned.

## Troubleshooting

**Commands don't appear.** Run `claude plugin list`. If the plugin is disabled, run `claude plugin enable autonomous-agent@llm-autonomous-agent-plugin-for-claude`, then restart Claude Code.

**A command says Python or a module is missing.** Install Python 3.10 or newer, then `pip install flask flask-cors pyyaml` for the dashboard and validators.

**`/learn:analytics` shows no data.** Nothing has been stored for this project yet. Run `/learn:init`, then any task or `/analyze:quality`.

**The dashboard port is in use.** It tries the next free port automatically, or pick one: `/monitor:dashboard --port 8080`.

More known problems and workarounds: [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
