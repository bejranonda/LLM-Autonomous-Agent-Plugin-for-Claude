"""Unit tests for lib/claude_plugin_validator.py (used by /validate:plugin).

Up to v8.5.0 it counted only top-level command files (1 of this plugin's 41,
which live in category folders), and warned about CRLF in Python files, which
Python reads fine, instead of in shell scripts, which bash cannot run with CRLF.
"""

import contextlib
import io
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

from claude_plugin_validator import ClaudePluginValidator

FRONTMATTER = "---\nname: {name}\ndescription: Does {name} things for the test plugin\n---\n\n# {name}\n\nBody text.\n"


def make_plugin(root):
    (root / ".claude-plugin").mkdir(parents=True)
    (root / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(
            {
                "name": "test-plugin",
                "version": "1.0.0",
                "description": "A plugin used only by the unit tests",
                "author": {"name": "Test"},
            }
        ),
        encoding="utf-8",
    )
    for folder in ("agents", "skills/demo", "commands/dev", "lib", "bin"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    (root / "agents" / "helper.md").write_text(FRONTMATTER.format(name="helper"), encoding="utf-8")
    (root / "skills" / "demo" / "SKILL.md").write_text(
        FRONTMATTER.format(name="demo").replace("---\n\n", "version: 1.0.0\n---\n\n", 1), encoding="utf-8"
    )
    (root / "commands" / "top.md").write_text(FRONTMATTER.format(name="top"), encoding="utf-8")
    (root / "commands" / "dev" / "nested.md").write_text(FRONTMATTER.format(name="nested"), encoding="utf-8")
    return root


def validate(root):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        result = ClaudePluginValidator(str(root)).validate_all()
    return result, output.getvalue()


def test_commands_in_category_folders_are_counted(tmp_path):
    _, output = validate(make_plugin(tmp_path))

    assert "Command files: 2/2 valid" in output


def test_crlf_in_python_files_is_not_a_warning(tmp_path):
    root = make_plugin(tmp_path)
    (root / "lib" / "tool.py").write_bytes(b"print('ok')\r\n")

    result, _ = validate(root)

    assert not [w for w in result["warnings"] if "CRLF" in w]


def test_crlf_in_shell_scripts_and_bin_is_a_warning(tmp_path):
    root = make_plugin(tmp_path)
    (root / "lib" / "run.sh").write_bytes(b"#!/bin/bash\r\necho ok\r\n")
    (root / "bin" / "tool").write_bytes(b"#!/usr/bin/env bash\r\necho ok\r\n")

    result, _ = validate(root)

    crlf = [w for w in result["warnings"] if "CRLF" in w]
    assert any("run.sh" in w for w in crlf)
    assert any("tool" in w for w in crlf)


def test_lf_shell_scripts_pass(tmp_path):
    root = make_plugin(tmp_path)
    (root / "lib" / "run.sh").write_bytes(b"#!/bin/bash\necho ok\n")

    result, _ = validate(root)

    assert not [w for w in result["warnings"] if "CRLF" in w]
