"""Unit tests for lib/validate-claude-plugin.py (run by CI before a release).

The script reference check makes a command, agent, skill or bin wrapper that
runs a missing lib/ script fail the build. Up to v8.5.0 it only recognized
${CLAUDE_PLUGIN_ROOT}/lib/..., $ROOT/lib/... and 'script': 'lib/...', so a
plain "python lib/missing.py" passed.
"""

import contextlib
import importlib.util
import io
import os

import pytest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "lib", "validate-claude-plugin.py")
_spec = importlib.util.spec_from_file_location("validate_claude_plugin", SCRIPT)
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("python ${CLAUDE_PLUGIN_ROOT}/lib/tool.py show", ["lib/tool.py"]),
        ('exec "$PY" "$ROOT/lib/tool.py" "$@"', ["lib/tool.py"]),
        ("{'script': 'lib/tool.py'}", ["lib/tool.py"]),
        ("python lib/tool.py --dir .claude-patterns", ["lib/tool.py"]),
        ("python3 -u ./lib/tool.py", ["lib/tool.py"]),
        ("bash lib/run.sh", ["lib/run.sh"]),
        ("create lib/auth_utils.py in your project", []),
        ("mypython lib/tool.py", []),
    ],
)
def test_script_reference_forms(text, expected):
    assert validator.SCRIPT_REFERENCE.findall(text) == expected


def test_missing_script_run_with_plain_python_is_an_issue(tmp_path):
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / "present.py").write_text("print('ok')\n", encoding="utf-8")
    (tmp_path / "commands").mkdir()
    (tmp_path / "commands" / "demo.md").write_text(
        "Run `python lib/present.py` and then `python lib/missing.py`.\n", encoding="utf-8"
    )

    with contextlib.redirect_stdout(io.StringIO()):
        issues, _ = validator.validate_script_references(tmp_path)

    assert issues == ["commands/demo.md runs lib/missing.py, which does not exist"]
