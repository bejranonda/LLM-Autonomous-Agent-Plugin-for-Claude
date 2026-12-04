# Testing Documentation

This document provides comprehensive information about the testing infrastructure for the Autonomous Agent Plugin.

## Overview

The tests cover the Python scripts in `lib/`, which commands run. Agents, skills and commands are prompts; `lib/validate-claude-plugin.py` checks their structure and that every script they run exists.

## Testing Guidelines: Fail Loudly (v8.4.0)

The single most important rule for this suite: **a test that cannot exercise its subject must FAIL, not skip.**

Do NOT use this pattern:

```python
try:
    from my_module import thing
    IMPORTS_AVAILABLE = True
except ImportError:
    IMPORTS_AVAILABLE = False

@pytest.mark.skipif(not IMPORTS_AVAILABLE, reason="my_module not available")
class TestThing:
    ...
```

It looks defensive, but it converts a renamed or deleted API into a green skip. In v8.4.0 this idiom was hiding 96 non-running tests (the suite reported "77 passed, 96 skipped" while those 96 tested nothing). Instead, import unconditionally at the top of the file (after putting `lib/` on `sys.path`):

```python
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))
from my_module import thing   # a missing/renamed symbol now fails at collection, loudly
```

Additional rules:

- **No OS-dependent assertions**: do not assert environment-variable case sensitivity. Windows `os.getenv` is case-insensitive, so such a test passes on Linux and fails on Windows. Test module logic, not OS behavior.
- **Utility classes in tests must not be named Test***: `pytest.ini` sets `python_classes = Test*`, so a `Test*`-named helper with an `__init__` triggers a `PytestCollectionWarning` and is never run. Name it `SomethingValidator`, not `TestSomethingValidator`.
- **Isolate state**: use `monkeypatch` for env vars and `tmp_path` + `monkeypatch.chdir` for anything that reads relative paths, so tests are deterministic regardless of the host.

## Metrics Must Mean What Their Name Says (v8.4.5)

A metric that silently reports the wrong number is worse than no metric at all - it looks authoritative while being misleading. The `quality_control_check.py` `Successful Imports` counter reported `1` for ~18 months because:

1. The loop computed `module_name = "lib.dashboard"` (a dotted path).
2. It called `importlib.import_module(module_name)`, which only resolves when the project root is on `sys.path` AND `lib` is importable as a package.
3. Neither was guaranteed when launched as `py lib/quality_control_check.py` (which puts `lib/` on `sys.path`, not the project root).
4. The resulting `ModuleNotFoundError` was caught and silently swallowed by an `except` clause.
5. Only files importable as top-level modules from `lib/` succeeded - hence `1`.

The score itself was unaffected (it uses `ast.parse()`-based `syntax_success_rate`, not the import counter), so the bug was invisible to anyone watching the score. Three lessons, now encoded in `docs/APPROACH_AND_METHOD.md`:

- **When a metric depends on environment state** (`sys.path`, env vars, CWD), prefer an API that takes the path explicitly (`importlib.util.spec_from_file_location`) over one that does implicit resolution (`importlib.import_module`).
- **Don't swallow exceptions in counters** - the silent `except` was the reason the bug survived every code review. If you must swallow, log to a separate diagnostics channel that someone might read.
- **Cross-check displayed metrics against ground truth** periodically. Running the validator once on a fresh checkout and reading *all* of its output (not just the score) would have caught this in 30 seconds.

## Lessons from v8.5.1: Test the Path Users Take

Every script in the v8.5.1 fixes passed its own checks in isolation. Each one broke on the path users actually take:

- `/learn:init` wrote `quality_history.json` as `{"history": []}`, while every other script reads and writes `quality_assessments`. Each script worked with a file it created itself; the first assessment stored after `/learn:init` failed. `tests/unit/test_quality_history_flow.py` now runs init, store and report in sequence.
- `learning_engine.py` wrote the same file as a bare list. Its own tests passed, and `status` worked on a store it had created, but failed on one created by `/learn:init`.
- `recommendation_engine.py` crashed on any task whose complexity stayed at the default ("add tests"). Nothing ran it with ordinary input.
- `agent_performance_tracker.py` and `group_performance_tracker.py` crashed on an empty store, which is the state of every fresh install.

So: test with a fresh, empty data directory, test with the files another script creates, and test the CLI the commands call, not only the class behind it.

## Running Tests

```bash
pip install -r requirements.txt
pytest                                # all tests (pytest.ini adds -v and --strict-markers)
pytest tests/unit/test_learning_analytics.py
pytest -k recommendation              # by name
ruff check lib/ tests/                # lint
python lib/validate-claude-plugin.py  # plugin checks, including missing script references
```

`config/requirements-test.txt` lists optional extras (pytest-xdist, pytest-mock and others). The suite doesn't need them.

## What Is Tested

160 tests:

| File | Tests | Covers |
|---|---|---|
| `tests/unit/test_learning_engine.py` | 22 | `learning_engine.py`: init, pattern capture, quality assessments, status |
| `tests/unit/test_detect_current_model.py` | 21 | `detect_current_model.py`: model detection from environment and process |
| `tests/unit/test_adaptive_quality_thresholds.py` | 20 | `adaptive_quality_thresholds.py`: threshold calculation |
| `tests/test_adaptive_quality_thresholds.py` | 20 | `adaptive_quality_thresholds.py`: project context and history |
| `tests/unit/test_agent_error_helper.py` | 17 | `agent_error_helper.py`: agent name suggestions, including `autonomous-agent:` names |
| `tests/unit/test_learning_analytics.py` | 17 | `learning_analytics.py` (`/learn:analytics`) |
| `tests/test_mobile_responsiveness.py` | 15 | Dashboard layout at phone and tablet sizes |
| `tests/unit/test_validate_claude_plugin.py` | 9 | `validate-claude-plugin.py`: which script references it finds |
| `tests/unit/test_recommendation_engine.py` | 6 | `recommendation_engine.py` (`/monitor:recommend`) |
| `tests/unit/test_claude_plugin_validator.py` | 4 | `claude_plugin_validator.py` (`/validate:plugin`) |
| `tests/unit/test_performance_trackers.py` | 4 | Agent and group performance summaries on an empty store |
| `tests/unit/test_quality_history_flow.py` | 5 | `quality_history.json` shared by `/learn:init`, `learning_engine.py`, assessment storage and the analytics report |

`tests/conftest.py` puts `lib/` on `sys.path` and holds shared fixtures. `tests/test_suite_validator.py` is a helper, not a test file.

## Test Markers

Defined in `pytest.ini`; `--strict-markers` rejects any other:

- `unit`, `integration`
- `slow`: deselect with `-m "not slow"`
- `windows`, `unix`, `cross_platform`

## Conventions

- Use `tmp_path` for every file a test writes, and `monkeypatch` for environment variables and `sys.argv`.
- Import the module under test unconditionally (see "Fail Loudly" above).
- When you fix a bug, add a test that fails without the fix. Check it: stash the fix, run the test, and see it fail.
- Scripts must print ASCII only. A test that renders output can assert this with `text.encode("ascii")`.

A minimal test file:

```python
"""Unit tests for lib/my_script.py."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

from my_script import build_report


def test_empty_store_reports_no_data(tmp_path):
    report = build_report(tmp_path)

    assert report["total"] == 0
```

## Continuous Integration

`.github/workflows/ci.yml` runs on every push to `main` and every pull request, on Ubuntu with Python 3.10:

1. `pip install -r requirements.txt`
2. `ruff check lib/ tests/`
3. `pytest tests/ -v`
4. `python lib/validate-claude-plugin.py`

Windows and macOS are not in CI. Before a release, also run the suite on Windows; the scripts use different file locking there (`msvcrt` instead of `fcntl`).

## Known Issues

- `test_learning_engine.py::TestLearningEngine::test_performance_benchmark` asserts that 100 pattern captures take under 5 seconds of wall-clock time. On a busy Windows machine it can take 3 to 5 seconds and fail occasionally. Re-run it before treating a failure as a regression.

## Troubleshooting

- **`ModuleNotFoundError` for a `lib/` module**: run pytest from the repository root, so `tests/conftest.py` can add `lib/` to the path.
- **`ModuleNotFoundError: No module named 'yaml'` or `psutil`**: `pip install -r requirements.txt`.
- **More detail on a failure**: `pytest -x --tb=long -s`.
