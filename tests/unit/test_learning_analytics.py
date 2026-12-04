"""Unit tests for lib/learning_analytics.py.

The script backs /learn:analytics. These tests cover the data layouts the
plugin actually writes, the two quality-score scales, and the rule that the
report never writes into the pattern store.
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

from learning_analytics import build_report, main, render_markdown, render_text, resolve_data_dir

NOW = datetime(2026, 1, 31, 12, 0, 0)


def write(directory, name, data):
    (directory / name).write_text(json.dumps(data), encoding="utf-8")


def assessments(scores):
    return {
        "quality_assessments": [
            {"timestamp": f"2026-01-{day:02d}T10:00:00Z", "overall_score": score, "task_type": "testing", "pass": score >= 70}
            for day, score in enumerate(scores, start=1)
        ]
    }


# --- empty and broken stores -------------------------------------------------


def test_missing_directory_reports_no_data_and_is_not_created(tmp_path):
    missing = tmp_path / "no-store"
    report = build_report(missing, now=NOW)

    assert report["has_data"] is False
    assert report["overview"]["total_patterns"] == 0
    assert "/learn:init" in report["insights"][0]
    assert not missing.exists()


def test_broken_json_becomes_a_warning_not_a_crash(tmp_path):
    (tmp_path / "patterns.json").write_text("{not json", encoding="utf-8")
    report = build_report(tmp_path, now=NOW)

    assert report["has_data"] is False
    assert any("patterns.json" in warning for warning in report["warnings"])


def test_report_does_not_write_into_the_store(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "bug_fix", "quality_score": 0.9}])
    before = sorted(p.name for p in tmp_path.iterdir())

    render_text(build_report(tmp_path, now=NOW))

    assert sorted(p.name for p in tmp_path.iterdir()) == before


# --- patterns ----------------------------------------------------------------


def test_scores_on_both_scales_are_normalised_to_100(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "a", "quality_score": 0.8}, {"task_type": "a", "quality_score": 90}])
    report = build_report(tmp_path, now=NOW)

    assert report["overview"]["average_quality"] == 85.0


def test_dict_wrapped_patterns_file_is_read(tmp_path):
    write(tmp_path, "patterns.json", {"version": "1.0", "patterns": [{"task_type": "refactoring", "quality_score": 80}]})
    report = build_report(tmp_path, now=NOW)

    assert report["overview"]["total_patterns"] == 1
    assert report["task_types"][0] == {"name": "refactoring", "count": 1, "average_quality": 80.0}


def test_falls_back_to_unified_data_with_nested_layout(tmp_path):
    write(tmp_path, "patterns.json", {"patterns": []})
    write(
        tmp_path,
        "unified_data.json",
        {
            "patterns": [
                {
                    "task_type": "release",
                    "execution": {"skills_used": ["git-automation"], "agents_delegated": ["version-release-manager"]},
                    "outcome": {"quality_score": 95, "success": True},
                }
            ]
        },
    )
    report = build_report(tmp_path, now=NOW)

    assert report["overview"]["total_patterns"] == 1
    assert report["overview"]["success_rate"] == 100.0
    assert report["skills"][0]["name"] == "git-automation"
    assert report["agents"][0]["name"] == "version-release-manager"


def test_skill_stats_are_derived_from_patterns(tmp_path):
    write(
        tmp_path,
        "patterns.json",
        [
            {"task_type": "bug_fix", "quality_score": 90, "success": True, "skills_used": ["code-analysis", "testing-strategies"]},
            {"task_type": "bug_fix", "quality_score": 70, "success": False, "skills_used": ["code-analysis"]},
        ],
    )
    skills = {s["name"]: s for s in build_report(tmp_path, now=NOW)["skills"]}

    assert skills["code-analysis"] == {"name": "code-analysis", "uses": 2, "success_rate": 50.0, "average_quality": 80.0}
    assert skills["testing-strategies"]["uses"] == 1


def test_recent_activity_counts_use_timestamps(tmp_path):
    write(
        tmp_path,
        "patterns.json",
        [
            {"task_type": "a", "quality_score": 80, "timestamp": "2026-01-30T09:00:00Z"},
            {"task_type": "a", "quality_score": 80, "timestamp": "2026-01-10T09:00:00"},
            {"task_type": "a", "quality_score": 80, "timestamp": "2025-06-01T09:00:00Z"},
            {"task_type": "a", "quality_score": 80},
        ],
    )
    overview = build_report(tmp_path, now=NOW)["overview"]

    assert overview["patterns_last_7_days"] == 1
    assert overview["patterns_last_30_days"] == 2


def test_zero_quality_task_type_is_flagged_as_weak(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "debugging", "quality_score": 0}, {"task_type": "debugging", "quality_score": 0}])
    insights = " ".join(build_report(tmp_path, now=NOW)["insights"])

    assert "'debugging' averages 0/100" in insights


# --- metrics files -----------------------------------------------------------


def test_metrics_files_take_precedence_over_derived_stats(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "a", "quality_score": 80, "skills_used": ["from-patterns"]}])
    write(
        tmp_path,
        "skill_metrics.json",
        {"skill_effectiveness": {"quality-standards": {"total_uses": 8, "success_rate": 0.875, "avg_contribution_score": 0.9}}},
    )
    write(
        tmp_path,
        "agent_metrics.json",
        {"agent_performance": {"orchestrator": {"total_tasks": 4, "successful_tasks": 3, "avg_quality_score": 90.0}}},
    )
    report = build_report(tmp_path, now=NOW)

    assert report["skills"] == [{"name": "quality-standards", "uses": 8, "success_rate": 87.5, "average_quality": 90.0}]
    assert report["agents"] == [{"name": "orchestrator", "uses": 4, "success_rate": 75.0, "average_quality": 90.0}]


# --- quality trend -----------------------------------------------------------


def test_trend_directions(tmp_path):
    cases = {
        "improving": [60, 62, 64, 80, 85, 90],
        "declining": [95, 94, 93, 70, 65, 60],
        "stable": [80, 81, 80, 81, 80, 81],
    }
    for expected, scores in cases.items():
        write(tmp_path, "quality_history.json", assessments(scores))
        assert build_report(tmp_path, now=NOW)["trend"]["direction"] == expected


def test_trend_needs_at_least_four_assessments(tmp_path):
    write(tmp_path, "quality_history.json", assessments([50, 90, 95]))
    report = build_report(tmp_path, now=NOW)

    assert report["trend"] == {"direction": "not enough data", "change": None}
    assert report["overview"]["total_assessments"] == 3
    assert round(report["overview"]["pass_rate"], 1) == 66.7


def test_assessments_are_sorted_by_time(tmp_path):
    data = assessments([70, 80, 90])
    data["quality_assessments"].reverse()
    write(tmp_path, "quality_history.json", data)

    assert [p["score"] for p in build_report(tmp_path, now=NOW)["quality_trend"]] == [70.0, 80.0, 90.0]


# --- rendering and CLI -------------------------------------------------------


def test_text_output_is_ascii(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "bug_fix", "quality_score": 90, "skills_used": ["code-analysis"]}])
    write(tmp_path, "quality_history.json", assessments([70, 80, 90, 95]))
    text = render_text(build_report(tmp_path, now=NOW))

    text.encode("ascii")
    assert "LEARNING ANALYTICS" in text
    assert "QUALITY TREND" in text


def test_markdown_contains_all_sections(tmp_path):
    write(tmp_path, "patterns.json", [{"task_type": "bug_fix", "quality_score": 90, "skills_used": ["code-analysis"]}])
    write(tmp_path, "quality_history.json", assessments([70, 80, 90, 95]))
    markdown = render_markdown(build_report(tmp_path, now=NOW))

    for heading in ("# Learning analytics", "## Overview", "## Quality trend", "## Skills", "## Task types", "## Insights"):
        assert heading in markdown


def test_cli_show_and_exports(tmp_path, capsys):
    store = tmp_path / "store"
    store.mkdir()
    write(store, "patterns.json", [{"task_type": "bug_fix", "quality_score": 90}])
    json_out = tmp_path / "out" / "analytics.json"
    md_out = tmp_path / "analytics.md"

    assert main(["show", "--dir", str(store)]) == 0
    assert "Patterns stored:" in capsys.readouterr().out
    assert main(["export-json", "--output", str(json_out), "--dir", str(store)]) == 0
    assert main(["export-md", "--output", str(md_out), "--dir", str(store)]) == 0

    assert json.loads(json_out.read_text(encoding="utf-8"))["overview"]["total_patterns"] == 1
    assert md_out.read_text(encoding="utf-8").startswith("# Learning analytics")


def test_data_dir_resolution_order(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "plugin-data"))
    assert resolve_data_dir("explicit") == type(tmp_path)("explicit")
    assert resolve_data_dir() == tmp_path / "plugin-data"

    monkeypatch.delenv("CLAUDE_PLUGIN_DATA")
    monkeypatch.chdir(tmp_path)
    assert resolve_data_dir() == tmp_path / ".claude-patterns"
