# Knowledge Management Paradigm

Starting in v8.1.0, the Autonomous Agent Plugin enforces strict knowledge decentralization aligned with Claude Code specifications.

## Environment Isolation

### Plugin Installation (`${CLAUDE_PLUGIN_ROOT}`)
All plugin code, agents, skills, commands, and Python utilities are installed to the plugin cache directory. Referenced via `${CLAUDE_PLUGIN_ROOT}` which Claude Code substitutes automatically.

### Persistent Data (`${CLAUDE_PLUGIN_DATA}`)
Scripts run without a directory option (`pattern_storage.py`, `learning_analytics.py`, the `bin/` wrappers) use Claude's plugin data directory, `~/.claude/plugins/data/{plugin-id}/`, when Claude Code sets this variable. This directory survives plugin updates. The slash commands pass `--dir .claude-patterns` instead, so their data is per project (below).

### Project Data (`.claude-patterns/`)
Per-project learning patterns are stored in `.claude-patterns/` within the user's working directory. This is project-scoped and not part of the plugin installation.

## Component Discovery

All components are auto-discovered by Claude Code's convention-based loader:
- **Skills**: `skills/<name>/SKILL.md` - loaded based on task context matching
- **Agents**: `agents/<name>.md` - available for delegation and user invocation
- **Commands**: `commands/<category>/<name>.md` - exposed as slash commands such as `/analyze:quality`; if another plugin uses the same name, the plugin-prefixed form (`/autonomous-agent:...`) reaches this one

## Inter-Group Knowledge

When consolidating knowledge across the Four-Tier workflow, the system uses `unified_data.json` with file-locked writes for race-free concurrency across operating systems. This reduces API payload overhead and synchronizes contextual performance data.

## External Brain MCP Integration (Optional, v8.4.5)

This plugin can optionally integrate with an **external Brain MCP server** (a separate project-memory service, not part of this plugin) for cross-project knowledge persistence. The Brain stores durable rules, recipes, anti-patterns, and reflexes indexed by project + user.

> **Naming clarity**: The plugin's internal "Brain" (Group 1: Strategic Analysis & Intelligence - 7 analysis agents) is **unrelated** to the external Brain MCP server. Internal Brain = agent group. External Brain = MCP service.

### Two storage layers, two scopes

| Layer | Location | Scope | Survives |
|---|---|---|---|
| Internal pattern storage | `.claude-patterns/` in project dir | Per-project | Project lifetime |
| External Brain MCP | External MCP server | User and/or project | Across sessions + repos |

### When to use which

- **Use `.claude-patterns/`** for transient runtime data: task queue, quality history, recent agent performance, dashboard data.
- **Use Brain MCP** for distilled durable rules: root-cause lessons, anti-patterns, procedures, security practices, environment quirks.

### Full integration guidelines

See [`docs/guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md`](guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md) for the complete connection protocol, retrieval-path differences, classifier guardrails, and recovery procedures.

## What Changed in v8.5.1

- `/learn:init` now creates `quality_history.json` with the `quality_assessments` key that the other scripts read and write. `assessment_storage.py` adds missing keys to files created by older versions, and `learning_engine.py`, which used a bare list, now uses the same shape. Existing `.claude-patterns/` folders keep working.
- Agent names in the docs and in `agent_error_helper.py` use the plugin prefix (`autonomous-agent:orchestrator`).
- Commands, skills and guides refer to commands by their current names (`/analyze:project`, not `/auto-analyze`).

## What Changed in v8.5.0

- The plugin's `settings.json` is removed. It made the orchestrator the main agent for every session (see the v8.2.0 entry below). Users opt in with `claude --agent autonomous-agent:orchestrator` or their own settings.
- `lib/learning_analytics.py` reads the pattern store from `--dir`, then `${CLAUDE_PLUGIN_DATA}`, then `.claude-patterns/`.
- Data from the maintainer's own runs (reports, databases, pattern files) is no longer tracked or shipped.

## What Changed in v8.4.5

- Fixed `quality_control_check.py` reporting `Successful Imports: 1` out of ~82 importable `lib/` modules. The dotted-path `importlib.import_module("lib.X")` call was sys.path-sensitive and silently swallowed `ModuleNotFoundError`; replaced with `importlib.util.spec_from_file_location` (file-based, sys.path-independent). Diagnostic prints from `dashboard.py` and `web_page_validator.py` are now redirected to `/dev/null` during `exec_module` so they don't pollute the report. Metric now reads `82` (was `1`).
- Same file's `documentation_coverage` formula stopped dividing by total-repo markdown count (which included archived reports under `data/reports/archive/` and crushed the percentage toward 0%). Denominator is now `100 + (agents*10) + (skills*10)`, reflecting component documentation quality rather than repo markdown volume.
- `pattern_storage.py` `_ensure_directory()` no longer pre-empts the `init` command's dict-wrapped schema by writing a bare `[]`. Fresh `/learn:init` is warning-free.
- Documented that the Semgrep Guardian `PreToolUse` hook is a separate user-level plugin (`semgrep@claude-plugins-official`), not anything this plugin ships. `docs/KNOWN_ISSUES.md` includes concrete disable instructions.

## What Changed in v8.4.4

- Corrected `CLAUDE.md`'s directory-structure diagram and feature claims about `patterns/autofix-patterns.json`. The file is gitignored, optional, computer-specific seed data - a fresh marketplace install has no `patterns/` directory at all.

## What Changed in v8.4.3

- Fixed `marketplace.json` version drift (re-introduced when v8.4.2 missed `marketplace.json` on the bump). `validate-claude-plugin.py` now self-checks that `marketplace.json` matches `plugin.json` and warns on drift.

## What Changed in v8.4.2

- Synced `.claude-plugin/marketplace.json` version and component-count description to the current release; it had drifted nine releases behind `plugin.json`.

## What Changed in v8.4.1

- Fixed the plugin'"'"'s own quality-check report path (was writing to a malformed triple-nested directory).
- Fixed the plugin'"'"'s own structure validator undercounting `commands/` due to a non-recursive glob.

## What Changed in v8.4.0

- Restored unit-test integrity: a `try/except ImportError -> @pytest.mark.skipif` pattern across five files was silently skipping 96 tests (every "covered" test was a no-op). Tests of live modules were rewritten against the real API with unconditional imports; tests of deleted modules were removed. The suite now fails loudly on a missing symbol instead of skipping.
- Hardened security: removed an `exec()` import primitive (`quality_control_check.py`), added path-traversal validation to `BackupManager.restore_backup()`, and HTML-escaped dashboard output.
- Pruned unimportable dead modules (`web_dashboard.py`, `debug_timeline.py`) that referenced deleted code.
- Reconciled documented component counts (36 agents, 27 skills, 41 commands) with actual repository contents.

## What Changed in v8.2.0

- Purged all non-ASCII characters from 25 Python utility scripts (zero Windows encoding errors)
- Trimmed 3 oversized agent system prompts (84% average line reduction)
- Removed 11 unused Python scripts from lib/
- Added bin/ executables for direct CLI access to key utilities
- Added settings.json to activate orchestrator automatically on plugin enable

## What Changed in v8.3.0

- Rewrote `lib/dashboard.py` from 6835 broken lines to 534 working lines (92% reduction)
- Dashboard now reads JSON data directly from `.claude-patterns/` with no intermediate data classes
- Removed all imports of deleted modules (`parameter_compatibility`, `unified_parameter_storage`, etc.)
- Flask app factory pattern (`create_app()`) replaces global app instance
- 11 working API endpoints replace 30+ broken ones
- 4-tab dark-theme dashboard with Chart.js visualizations and auto-refresh

## What Changed in v8.1.0

- Removed non-standard frontmatter keys from all components (they were invisible to Claude Code's plugin loader)
- Replaced `<plugin_path>` and `python lib/` references with `${CLAUDE_PLUGIN_ROOT}/lib/` for marketplace compatibility
- Cleaned dead Python import code from agent system prompts
