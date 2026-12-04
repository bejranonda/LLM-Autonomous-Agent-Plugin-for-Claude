"""Unit tests for lib/recommendation_engine.py.

The engine backs /monitor:recommend and bin/recommend. Up to v8.5.0,
analyze_task() raised UnboundLocalError for any task whose complexity stayed
at the default (for example "add tests"), so both crashed on most input.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import recommendation_engine
from recommendation_engine import RecommendationEngine


def engine(tmp_path):
    return RecommendationEngine(str(tmp_path))


def test_default_complexity_is_medium(tmp_path):
    # "add" (weight 1) does not beat the default score of 1, which used to crash
    analysis = engine(tmp_path).analyze_task("add tests")

    assert analysis["complexity"] == "medium"
    assert analysis["type"] in ("testing", "feature-implementation")


def test_task_without_complexity_keywords_is_medium(tmp_path):
    assert engine(tmp_path).analyze_task("documentation for the api")["complexity"] == "medium"


def test_high_complexity_is_detected(tmp_path):
    analysis = engine(tmp_path).analyze_task("implement a new system from scratch with multiple services")

    assert analysis["complexity"] == "high"


def test_empty_task_returns_defaults(tmp_path):
    analysis = engine(tmp_path).analyze_task("")

    assert analysis["complexity"] == "medium"
    assert analysis["type"] == "general"


def test_recommendations_work_without_stored_patterns(tmp_path):
    recommendations = engine(tmp_path).generate_enhanced_recommendations("add tests")

    assert recommendations["task_analysis"]["complexity"] == "medium"
    assert "primary_recommendation" in recommendations


def test_cli_json_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["recommendation_engine.py", "--task", "fix typo", "--dir", str(tmp_path), "--format", "json"])

    recommendation_engine.main()

    output = json.loads(capsys.readouterr().out)
    assert output["task_analysis"]["original"] == "fix typo"
