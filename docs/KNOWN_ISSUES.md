# Known Issues

Issues fixed in each release, then the ones that remain.

## Resolved in v8.5.1

Found by running every example in the documentation on a fresh install.

- **[FIXED] `/learn:init` broke quality assessment storage**: `pattern_storage.py init` wrote `quality_history.json` as `{"history": []}`, while `assessment_storage.py`, the dashboard and `learning_analytics.py` use `quality_assessments`. The first assessment stored after `/learn:init` failed with `KeyError`. `init` now writes `quality_assessments`, and `assessment_storage.py` adds missing keys to files that older versions created.
- **[FIXED] `learning_engine.py` used a different file shape**: it stored `quality_history.json` as a bare list, so its `status` failed after `/learn:init`, and its assessments showed as 0 in the dashboard. It now uses the shared shape and still reads old list files.
- **[FIXED] Assessments without an execution time crashed**: `assessment_storage.py` compared a missing `execution_time_minutes` with a number.
- **[FIXED] `/monitor:recommend` and `bin/recommend` crashed** with `UnboundLocalError` for any task whose complexity stayed at the default, such as "add tests".
- **[FIXED] Performance summaries crashed on a fresh install**: `agent_performance_tracker.py` and `group_performance_tracker.py` raised `KeyError` when there was no data yet.
- **[FIXED] `/validate:plugin` scored this plugin 0/100**: `claude_plugin_validator.py` counted only top-level command files (1 of 41) and warned about CRLF in Python files instead of shell scripts. It now scores 100/100.
- **[FIXED] Wrong agent naming advice**: `agent_error_helper.py` told users to call agents without the `autonomous-agent:` prefix, which plugin agents need.
- **[FIXED] Commands suggested commands that don't exist**: 16 command files and 3 skills still used names from before the category folders (`/auto-analyze`, `/quality-check`, `/organize-workspace` and others), plus `/apply-pr-fixes` and `/apply-fix`, which never existed.
- **[FIXED] `lib/scripts/validate-plugin.sh` and `.bat` ran deleted scripts.**
- **[REMOVED] `lib/test_prevention_system.py`** imported modules that no longer exist.

## Resolved in v8.5.0

- **[FIXED] `/learn:analytics` had no script behind it**: `lib/learning_analytics.py` was added.
- **[FIXED] Skills and agents ran scripts that don't exist**. `lib/validate-claude-plugin.py` now fails CI when a component runs a missing script.
- **[FIXED] Installing the plugin replaced your main agent** with the orchestrator. See [UPGRADE_GUIDE.md](../UPGRADE_GUIDE.md) to opt back in.
- **[REMOVED]** Reports, databases and pattern data from the maintainer's machine, and `bin/quality-check`.

## Resolved in v8.4.5

- **[FIXED] Misleading `Successful Imports` metric**: `quality_control_check.py` reported `Successful Imports: 1` out of ~82 importable `lib/` modules. The loop computed `module_name = "lib.dashboard"` and called `importlib.import_module()`, which only resolves when both the project root is on `sys.path` and `lib` is importable as a package - neither was guaranteed when launched as `py lib/quality_control_check.py`. Replaced with `importlib.util.spec_from_file_location` + `exec_module` (file-based, `sys.path`-independent) and added stdout/stderr redirection during `exec_module` so top-level prints from `dashboard.py`/`web_page_validator.py` no longer pollute the report. Metric now correctly reports `82`; the 100/100 score was unaffected because scoring uses `ast.parse()`-based `syntax_success_rate`.
- **[FIXED] Non-recursive command glob in quality_check**: same class of bug as v8.4.1's `validate-claude-plugin.py` fix - `glob("*.md")` on `commands/` missed the 10 category subfolders. Now `glob("**/*.md")`, reporting `41 commands` (was `1`).
- **[FIXED] `documentation_coverage` denominator**: previously divided the README + agents + skills score by the total count of *all* markdown files in the repo (including archived reports), driving the percentage toward 0% as docs grew. Renormalized against `100 + (agents * 10) + (skills * 10)` so the percentage reflects component documentation quality, not repo markdown volume.
- **[FIXED] `pattern_storage.py` bootstrap schema**: `_ensure_directory()` wrote a bare `[]` when the patterns file was missing, which pre-empted `init`'s correct dict-wrapped schema and produced a spurious validate warning on fresh `/learn:init`. Bootstrap write now uses the same dict shape as `init`.
- **[FIXED] Dashboard favicon 404**: `dashboard.py` HTML head now includes `<link rel="icon" href="data:,">`, eliminating the per-page-load `favicon.ico` 404 in the browser console. `web_page_validator.py` reports `0 errors detected`.
- **[FIXED] Stale bug citation**: `commands/debug/eval.md` referenced `random.uniform() in dashboard.py:710-712` but `dashboard.py` was rewritten in v8.3.0 (6835 -> 452 lines) and has no `random` usage. Target marked `(RESOLVED in v8.3.0 - kept as a worked example)`.
- **[DOCUMENTED] Semgrep Guardian `PreToolUse` hook**: expanded the existing one-line note (see "Data & Tooling Integrity" below) with concrete disable instructions, after a session-long investigation confirmed the hook is the separate user-level `semgrep@claude-plugins-official` plugin, not anything shipped by this plugin.

## Resolved in v8.4.4

- **[FIXED] Misleading shipped-component claim**: `CLAUDE.md` listed `patterns/autofix-patterns.json` in the shipped directory-structure diagram and claimed a fixed "24 Auto-Fix Patterns" feature, but the file is gitignored, optional, computer-specific seed data - a fresh marketplace install has no `patterns/` directory at all. Found by validating a clean cache install (419 tracked files) instead of the long-lived dev directory, which had a stale untracked copy from 2025-10-22.
## Resolved in v8.4.3

- **[FIXED] Marketplace version drift (again)**: the 8.4.2 version bump updated `plugin.json`/`CLAUDE.md`/`README.md` but missed `marketplace.json`, immediately reintroducing the v8.4.2 fix. `validate-claude-plugin.py` now checks `marketplace.json` against `plugin.json` and warns on drift, so this is caught automatically going forward.

## Resolved in v8.4.2

- **[FIXED] Stale marketplace listing**: `.claude-plugin/marketplace.json` (the listing shown when browsing/installing from the marketplace) was stuck at `version: 8.0.0` with stale component counts — nine releases behind `plugin.json`. Synced to the current release with accurate counts.

## Resolved in v8.4.1

- **[FIXED] Malformed report path**: `quality_control_check.py` wrote its detailed report to a literal triple-nested path `.claude/data/data/data/reports/...` instead of the documented `.claude/reports/...` convention.
- **[FIXED] Undercounted commands**: `validate-claude-plugin.py` used a non-recursive `glob("*")` on `commands/`, which is organized into 10 category subfolders, so it reported 11 "files" instead of the actual 41 command definitions. Counting is now recursive per component type.

## Resolved in v8.4.0

- **[FIXED] Test-suite false confidence**: The unit suite reported `77 passed / 96 skipped`, but every skip was a `try/except ImportError -> @pytest.mark.skipif` guard that silently turned a real failure into a green skip. `test_detect_current_model` and `test_agent_error_helper` imported renamed/removed symbols; `test_plugin_validator`, `test_dashboard_validator`, and `test_simple_validation` tested deleted modules. The two live-module tests were rewritten against the real API (no skip guard); the three orphaned files were removed. Suite now: `113 passed, 0 skipped, 0 warnings`.
- **[FIXED] exec() code-injection primitive**: `quality_control_check.py` built import statements from filename-derived strings and ran them via `exec()`. Replaced with `importlib.import_module()`.
- **[FIXED] Backup path traversal (latent)**: `BackupManager.restore_backup()` now rejects a `backup_id` that escapes the backup directory before any filesystem access (legitimate missing IDs still raise `FileNotFoundError`).
- **[FIXED] Unimportable dead modules**: `lib/web_dashboard.py` (called `sys.exit(1)` at import) and `lib/debug_timeline.py` (imported the removed `DashboardDataCollector`) deleted; both referenced deleted code with no live callers.
- **[FIXED] pytest collection warning**: utility class `TestSuiteValidator` renamed to `SuiteValidator` so pytest stops trying to collect it.
- **[FIXED] Documentation drift**: corrected component counts (36 agents, 27 skills, 41 commands) and the plugin-manifest version reference in CLAUDE.md.

## Resolved in v8.3.0

- **[FIXED] Dashboard Syntax Error**: `lib/dashboard.py` had an unterminated triple-quoted string (197 quotes, odd count) causing SyntaxError at line 6835. Complete rewrite reduced it to 534 working lines.
- **[FIXED] Dashboard Import Failures**: Dashboard imported deleted modules (`parameter_compatibility`, `unified_parameter_storage`, `detect_current_model` at import time). Rewrite uses zero local module dependencies - reads JSON directly.
- **[FIXED] Flask App Not Starting**: `app = Flask(__name__)` was commented out. New version uses Flask app factory pattern (`create_app()`).
- **[FIXED] Dashboard HTML Bloat**: 3655 lines of inline HTML replaced with 190-line dark-theme template using Chart.js from CDN.
- **[FIXED] Broken API Endpoints**: 30+ endpoints (many returning 404 or errors) consolidated to 11 working endpoints.

## Resolved in v8.2.0

- **[FIXED] Windows UnicodeEncodeError**: All 103 non-ASCII characters removed from 25 Python scripts. Zero non-ASCII characters remain in lib/*.py.
- **[FIXED] Oversized Agent Prompts**: learning-engine (1642→208 lines), dev-orchestrator (759→135 lines), security-auditor (755→152 lines) trimmed by 80-87%.
- **[FIXED] Unused Scripts**: 11 unreferenced Python scripts removed from lib/ to reduce install size.
- **[FIXED] Duplicate Skill File**: Removed redundant TRANSCENDENT_AI_SYSTEMS.md (SKILL.md already existed).

## Resolved in v8.1.0

- **[FIXED] Installation Failure**: "agents: Invalid input" error caused by non-standard frontmatter keys in agent files (group, category, tier, etc.). All 36 agents now use only spec-compliant frontmatter.
- **[FIXED] Path Discovery**: Legacy `find`-based path resolution replaced with `${CLAUDE_PLUGIN_ROOT}` across 81 files. Scripts now work correctly when installed from marketplace.
- **[FIXED] Orchestrator Bloat**: Removed ~230 lines of non-functional Python import code embedded in the orchestrator markdown system prompt.
- **[FIXED] Missing SKILL.md**: `transcendent-ai-systems` skill was missing its SKILL.md file (had TRANSCENDENT_AI_SYSTEMS.md instead).
- **[FIXED] YAML Parse Errors**: Fixed broken frontmatter in `analyze:project`, `workspace:organize`, and `evolve:transcendent` commands.
- **[FIXED] Invalid model values**: Removed `model: inherit` from 25 agent files (not a valid value; omitting the field achieves the same default behavior).

## Remaining Known Issues

### Data Storage
- **Local Fallback Persistence**: If the plugin operates outside an initialized Claude Code environment (where `${CLAUDE_PLUGIN_DATA}` is undefined), data saves to `.claude-patterns/` in the CWD. Switching directories can fragment patterns.
- **Concurrency Locks on Windows**: High-volume sequential tasks on Windows use `msvcrt` locks in `pattern_storage.py`. There may be 1-5ms delays during heavy multi-agent logging.

### Sub-Agent Execution
- **Long-Running Process Limits**: Certain Python validation scripts (like headless browser testing) may timeout under Claude Code's default step execution timer if they exceed ~180 seconds.
- **Terminal Parsing Variations**: PowerShell/CMD output parsing differs per system. Workarounds are included but rely on standard stderr.

### Plugin Size
- **Large lib/ Directory**: 61 scripts (about 23,000 lines) are bundled. Not all are used by agents or commands. Future versions may prune unused utilities.

### Tests
- **Timing test can fail on a busy machine**: `test_learning_engine.py::TestLearningEngine::test_performance_benchmark` requires 100 pattern captures to finish in under 5 seconds. On a loaded Windows machine it occasionally takes longer. Re-run it before treating a failure as a regression.

### Data & Tooling Integrity
- **Auto-fix pattern count mismatch**: `patterns/autofix-patterns.json` declares `statistics.total_patterns: 24`, but only 19 patterns are actually defined across the category arrays (typescript 5, python 5, javascript 3, build_config 3, api_contract 3). Either 5 patterns are unwritten or the statistics block is stale.
- **Stale manual test script**: `scripts/testing/test_metrics_kpi_system.py` still has one deferred reference to the deleted `token_monitoring_dashboard` and a `sys.path` that assumes repo root. It is a standalone manual script (not part of the `pytest` suite), kept pending a decision on the token-monitoring feature.
- **Editor hook may block edits (NOT part of this plugin)**: The official `semgrep@claude-plugins-official` Claude Code plugin installs a Semgrep Guardian `PreToolUse` hook that fails *closed* when unauthenticated, blocking all `Bash`/`Edit`/`Write` operations in the session with `Not logged into Semgrep Guardian. Ask the guardian mcp to login.` This plugin ships no `PreToolUse` hooks at all. To restore tool access: either (a) log in via `/mcp` -> Semgrep Guardian -> Login, or (b) disable the plugin by setting `"semgrep@claude-plugins-official": false` in `~/.claude/settings.json` and restarting Claude Code.
- **Brain MCP oracle under-ranks new project-scoped knowledge (NOT part of this plugin)**: When using the external Brain MCP server (optional, separate service), `brain_ask_oracle(query)` may return "no knowledge" for items you taught minutes ago, while `brain_retrieve_knowledge(query, projectId=<id>)` surfaces them with similarity 0.50-0.88. Root cause: oracle ranking applies a cold-start penalty to items with `usageCount: 0` and favors user-scoped over project-scoped items. Workaround: query with explicit `projectId`. Ranking improves naturally as items accrue `usageCount`. See `docs/guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md`.
- **Brain MCP transport drops without auto-reconnect (NOT part of this plugin)**: The Brain MCP client SDK does not auto-reconnect on server restart, 30-min orphan sweep, or network blip. Symptoms: tools return "Server not initialized" or disappear from the function list. Recovery: `/mcp` -> reconnect, or fully restart Claude Code (not just `/compact`). Retrying a failing call in a loop will not recover the session.
- **Auto-mode classifier blocks Brain MCP settings.json permission self-grants (NOT a bug)**: When `permissions.defaultMode: "auto"`, the classifier prevents agents from editing `~/.claude/settings.json` to add `mcp__brain__*` entries to `permissions.allow`. This is a deliberate permission-self-grant guardrail, not a classifier bug. To add Brain tools to your allow list, edit the file manually. See `docs/guidelines/BRAIN_MCP_INTEGRATION_GUIDELINES.md`.

## Reporting Issues
If you encounter issues, update to the latest version first (see [INSTALLATION.md](INSTALLATION.md)) and run `/validate:plugin`. Open an issue on [GitHub](https://github.com/bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude/issues). Report security problems privately, as described in [SECURITY.md](../SECURITY.md).
