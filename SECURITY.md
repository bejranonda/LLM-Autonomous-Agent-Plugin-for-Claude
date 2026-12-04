# Security policy

## Reporting a vulnerability

Please report security problems privately, not in a public issue: open the repository's **Security** tab and click **Report a vulnerability**, or go to <https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude/security/advisories/new>.

Include what you found, how to reproduce it, and which version you used (`claude plugin list` shows it). This is a hobby project, so replies can take a few days.

## Supported versions

Only the latest release gets fixes. Update with `claude plugin update autonomous-agent@llm-autonomous-agent-plugin-for-claude`, or `/plugin` in a session.

## What is in scope

- The Python scripts in `lib/` and the wrappers in `bin/`
- The dashboard (`/monitor:dashboard`), which listens on `127.0.0.1` unless you pass `--host`
- Agent, skill or command instructions that could make Claude run something harmful without the user asking for it

Problems in Claude Code itself go to Anthropic, not here.
