# Release Notes v8.5.1 - Fixes Found by Testing the Docs

**Version**: 8.5.1
**Release Date**: 2026-12-04
**Type**: Patch Release (bug fixes, documentation)

## Overview

For this release every command shown in the installation guide and the `lib/` documentation was run on a fresh install, starting with an empty `.claude-patterns/` folder. That found five crashes that the tests had missed, because each script was only tested with data it created itself. Review of this release found a sixth of the same kind in `learning_engine.py`. They are fixed, each with a test that fails without the fix, and the documentation now describes what ships.

## Upgrade notes

```bash
claude plugin marketplace update llm-autonomous-agent-plugin-for-claude
claude plugin update autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Restart Claude Code afterwards. If you ran `/learn:init` with an earlier version, your `quality_history.json` is repaired the next time a quality assessment is stored. Nothing in it is removed.

## Fixed

| What you saw | Cause | Fix |
|---|---|---|
| Quality assessments not saved after `/learn:init` (`KeyError: 'quality_assessments'`) | `init` wrote `quality_history.json` with a `history` key; every other script uses `quality_assessments` | `init` writes `quality_assessments`; `assessment_storage.py` adds missing keys to older files |
| `learning_engine.py status` failed after `/learn:init`; its assessments showed as 0 in the dashboard | It wrote `quality_history.json` as a bare list with only `quality_score` (0 to 1) | Uses the shared shape, reads old list files, also writes `overall_score` |
| Storing an assessment without an execution time crashed | `None < 5` comparison | Only checked when a time was recorded |
| `/monitor:recommend` crashed (`UnboundLocalError`) | No complexity was set when no keyword matched | Defaults to `medium` |
| Agent and group performance summaries crashed on a fresh install | Missing keys when no data exists | Return an empty summary |
| `/validate:plugin` scored this plugin 0/100 | Counted only top-level command files (1 of 41); checked CRLF in Python files instead of shell scripts | Searches category folders; checks `*.sh` and `bin/` |
| Wrong advice when an agent name wasn't found | `agent_error_helper.py` said to drop the `autonomous-agent:` prefix | Recommends prefixed names and accepts them |
| Commands suggested `/auto-analyze`, `/quality-check`, `/apply-fix` and similar | Names from before the category folders, or commands that never existed | 16 command files and 3 skills use current names |
| `lib/scripts/validate-plugin.sh` and `.bat` failed | Ran deleted scripts | Run `lib/validate-claude-plugin.py` |
| `/learn:predict` showed HTTP API examples | There is no API | Removed; points to `learning_analytics.py export-json` |

`validate-claude-plugin.py` now also finds scripts run as `python lib/...` or `bash lib/...`, so CI catches more missing scripts.

## Documentation

- **Rewritten from what ships**: `docs/INSTALLATION.md` (marketplace install, offline install, `--plugin-dir`, update, uninstall, troubleshooting; every step tested in a clean configuration), `lib/README.md`, `lib/VALIDATION_README.md`, and the test and structure sections of `TESTING.md` and `STRUCTURE.md`.
- **Updated**: `UPGRADE_GUIDE.md` (upgrading to 8.5.x), `AGENT_USAGE_GUIDE.md` (`autonomous-agent:` names), `docs/PR_REVIEW_SYSTEM.md`, `docs/guidelines/RESULT_PRESENTATION_GUIDELINES.md`, `docs/FOUR_TIER_ARCHITECTURE.md`, `docs/KNOWN_ISSUES.md`.
- **Archived**: `ALTERNATIVE_INSTALLATION_GUIDE.md` moved to `docs/archive/`.

## Validation

| Check | Result |
|---|---|
| `pytest tests/` | 160 passed |
| `ruff check lib/ tests/` | All checks passed |
| `python lib/validate-claude-plugin.py` | 100/100, all script references present |
| `python lib/claude_plugin_validator.py --dir .` | 100/100 |
| `claude plugin validate .` | Passed with the 2 expected warnings described in the v8.5.0 notes |

## Known issue

`test_performance_benchmark` in `tests/unit/test_learning_engine.py` has a 5-second wall-clock limit and occasionally fails on a busy machine. Re-run it before treating a failure as a regression.

## Files changed

- Fixed: `lib/pattern_storage.py`, `lib/assessment_storage.py`, `lib/recommendation_engine.py`, `lib/agent_performance_tracker.py`, `lib/group_performance_tracker.py`, `lib/claude_plugin_validator.py`, `lib/agent_error_helper.py`, `lib/learning_engine.py`, `lib/validate-claude-plugin.py`, `lib/comprehensive_performance_test.py`, `lib/scripts/validate-plugin.sh`, `lib/scripts/validate-plugin.bat`
- Added tests: `test_recommendation_engine.py`, `test_performance_trackers.py`, `test_quality_history_flow.py`, `test_claude_plugin_validator.py`, `test_validate_claude_plugin.py`; two tests in `test_agent_error_helper.py`
- Removed: `lib/test_prevention_system.py`
- Updated: 17 command files, 4 skills, `agents/pr-reviewer.md`, `.gitattributes`, and the documentation listed above
