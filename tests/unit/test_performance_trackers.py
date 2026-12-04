"""Unit tests for the summary of lib/agent_performance_tracker.py and
lib/group_performance_tracker.py on a fresh install, before any task is recorded.

Up to v8.5.0 both crashed there: the agent tracker returned a summary without
the keys its own CLI prints (KeyError: 'average_quality_score'), and the group
tracker read metadata.last_updated, which only exists after the first record.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import agent_performance_tracker
import group_performance_tracker
from agent_performance_tracker import AgentPerformanceTracker
from group_performance_tracker import GroupPerformanceTracker


def test_agent_summary_without_data_has_full_shape(tmp_path):
    summary = AgentPerformanceTracker(str(tmp_path)).get_performance_summary()

    assert summary["total_agents"] == 0
    assert summary["average_quality_score"] == 0
    assert summary["average_success_rate"] == 0
    assert summary["top_performers"] == []
    assert summary["weak_performers"] == []


def test_agent_summary_cli_without_data(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["agent_performance_tracker.py", "--storage-dir", str(tmp_path), "--action", "summary"])

    agent_performance_tracker.main()

    assert "Avg Quality: 0.0" in capsys.readouterr().out


def test_group_summary_without_data(tmp_path):
    summary = GroupPerformanceTracker(str(tmp_path)).get_performance_summary()

    assert summary["tracking_period"]["last_updated"]


def test_group_summary_cli_without_data(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["group_performance_tracker.py", "--storage-dir", str(tmp_path), "--action", "summary"])

    group_performance_tracker.main()

    assert "Group Performance Summary" in capsys.readouterr().out
