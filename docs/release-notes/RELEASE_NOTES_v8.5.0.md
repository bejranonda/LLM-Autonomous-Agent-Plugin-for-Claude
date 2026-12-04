# Release Notes v8.5.0 - Publish Readiness

**Version**: 8.5.0
**Release Date**: 2026-12-04
**Type**: Minor Release (behavior change, fixes, repository cleanup)

## Overview

This release gets the plugin ready to be published and installed by people other than its author. Every script the plugin tells Claude to run now exists, installing the plugin no longer changes your main agent, and nothing from the maintainer's machine ships with it.

## Upgrade notes

- **Your main agent is no longer switched to the orchestrator.** Up to 8.4.5, enabling the plugin made every session run as the orchestrator. If you want that, start Claude Code with `claude --agent autonomous-agent:orchestrator`, or add `"agent": "autonomous-agent:orchestrator"` to your own `~/.claude/settings.json` or a project's `.claude/settings.json`.
- **`quality-check` is gone from `bin/`.** It ran a script that had been deleted. Use `/analyze:quality` instead.
- Your pattern data in `${CLAUDE_PLUGIN_DATA}` or `.claude-patterns/` is not touched.

## Key changes

### Fixed: `/learn:analytics`

The command and the `learning-analytics` wrapper ran `lib/learning_analytics.py`, which did not exist. The new script is read-only and reads the files the plugin already writes: `patterns.json` (or `unified_data.json`), `quality_history.json`, `skill_metrics.json` and `agent_metrics.json`.

```bash
learning-analytics show                       # overview, quality trend, skills, agents, task types, insights
learning-analytics export-md --output report.md
learning-analytics export-json --output report.json
```

It handles quality scores stored as 0-1 or 0-100, both pattern layouts the plugin has used, and broken or missing files. 17 new tests bring the suite to 130.

### Fixed: references to scripts that do not exist

Commands, agents and skills are prompts, so a renamed or deleted script fails only when someone runs the command. This release found and fixed 16 such references:

| Where | Missing script | Fix |
|---|---|---|
| `/learn:analytics`, `bin/learning-analytics`, orchestrator | `learning_analytics.py` | Implemented |
| `bin/quality-check` | `quality_tracker.py` | Wrapper removed |
| `orchestrator-implementation` skill | 10 scripts for `/learn:performance`, `/monitor:recommend`, `/validate:plugin`, `/validate:web` and five `/workspace:*` commands | Routes removed, the commands follow their own files |
| `post-execution-validator` agent | `api_contract_validator.py`, `performance_comparison.py`, `preference_validator.py` | Replaced with the `api-contract-validator` agent, project benchmarks, and `user_preference_learner.py` |
| `claude-plugin-validator` agent | `claude-plugin-validator.py` | Corrected to `claude_plugin_validator.py` |

`lib/validate-claude-plugin.py` now checks every script reference and fails if one is missing, and CI runs it on every push and pull request.

### Changed: `bin/` wrappers

The four wrappers use `python3` only if it runs, otherwise `python`, so they work on Windows where `python3` is often a Microsoft Store stub. They also work without `CLAUDE_PLUGIN_ROOT`, and `.gitattributes` keeps them LF on Windows checkouts.

### Removed: maintainer data

The repository tracked files from the maintainer's own runs: 145 archived reports, 5 SQLite databases, old dashboard backups, pattern data and test fixtures, and docs containing local paths such as `D:\...` and `C:\Users\...`. They are no longer tracked or installed, and `.gitignore` keeps them out. Tracked files went from 558 to 397.

### Added: `SECURITY.md`

Security problems can now be reported privately through GitHub's private vulnerability reporting.

## Validation

| Check | Result |
|---|---|
| `pytest tests/` | 130 passed |
| `ruff check lib/ tests/` | All checks passed |
| `python lib/validate-claude-plugin.py` | 100/100, 11 script references, all present |
| `claude plugin validate .` | Passed with 2 expected warnings, see below |

`claude plugin validate .` still warns that the root `CLAUDE.md` is not loaded as plugin context (it is the contributor guide, and isn't meant to be) and that the claude.ai plugin directory does not accept plugins with a `bin/` folder. Claude Code itself loads `bin/` normally.

## Files changed

- Added: `lib/learning_analytics.py`, `tests/unit/test_learning_analytics.py`, `SECURITY.md`, `.gitattributes`
- Removed: `settings.json`, `bin/quality-check`, `data/`, `lib/backups/`, `.claude-patterns-test/`, `.dashboard-migration-backup/`
- Moved: four internal reports to `docs/archive/`, `MIGRATION_v7.17.0.md` to `docs/releases/`
- Updated: `skills/orchestrator-implementation/SKILL.md`, `agents/post-execution-validator.md`, `agents/claude-plugin-validator.md`, `commands/learn/analytics.md`, `bin/*`, `lib/validate-claude-plugin.py`, `.github/workflows/ci.yml`, `requirements.txt`, `README.md`, `CLAUDE.md`, `CHANGELOG.md` and docs
