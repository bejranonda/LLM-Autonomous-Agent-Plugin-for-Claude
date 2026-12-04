"""End-to-end check of quality_history.json across the scripts that share it.

Up to v8.5.0, `pattern_storage.py init` (run by /learn:init) wrote
{"history": []}, while assessment_storage, the dashboard and learning_analytics
use "quality_assessments". The first assessment stored after /learn:init then
failed with KeyError: 'quality_assessments'. learning_engine.py wrote a bare
list, so its `status` failed after /learn:init, and assessment_storage could not
add to a file that learning_engine.py had created.
"""

import json
import os
import subprocess
import sys

LIB = os.path.join(os.path.dirname(__file__), "..", "..", "lib")
sys.path.insert(0, LIB)

from assessment_storage import AssessmentStorage
from learning_analytics import build_report
from learning_engine import LearningEngine


def run(script, *args):
    return subprocess.run(
        [sys.executable, os.path.join(LIB, script), *args], capture_output=True, text=True, timeout=60
    )


def assessment(score):
    return {
        "command_name": "analyze-quality",
        "assessment_type": "quality-control",
        "overall_score": score,
        "breakdown": {},
        "details": {},
        "issues_found": [],
        "recommendations": [],
    }


def test_init_then_store_assessment_then_report(tmp_path):
    store = tmp_path / ".claude-patterns"

    assert run("pattern_storage.py", "--dir", str(store), "init").returncode == 0
    assert json.loads((store / "quality_history.json").read_text(encoding="utf-8")) == {"quality_assessments": []}

    assert AssessmentStorage(str(store)).store_assessment(assessment(88)) is True

    history = json.loads((store / "quality_history.json").read_text(encoding="utf-8"))
    assert [a["overall_score"] for a in history["quality_assessments"]] == [88]
    assert build_report(store)["overview"]["total_assessments"] == 1


def test_validate_accepts_a_fresh_store(tmp_path):
    store = tmp_path / ".claude-patterns"
    run("pattern_storage.py", "--dir", str(store), "init")

    result = run("pattern_storage.py", "--dir", str(store), "validate")

    assert result.returncode == 0
    report = json.loads(result.stdout)
    assert report["valid"] is True
    assert report["errors"] == []
    assert report["warnings"] == []


def test_store_assessment_upgrades_old_history_file(tmp_path):
    store = tmp_path / ".claude-patterns"
    store.mkdir()
    # Shape written by /learn:init before v8.5.1
    (store / "quality_history.json").write_text(json.dumps({"history": []}), encoding="utf-8")

    assert AssessmentStorage(str(store)).store_assessment(assessment(75)) is True

    history = json.loads((store / "quality_history.json").read_text(encoding="utf-8"))
    assert [a["overall_score"] for a in history["quality_assessments"]] == [75]


def test_learning_engine_works_on_a_store_created_by_init(tmp_path):
    store = tmp_path / ".claude-patterns"
    run("pattern_storage.py", "--dir", str(store), "init")

    status = run("learning_engine.py", "--data-dir", str(store), "status")
    added = run(
        "learning_engine.py", "--data-dir", str(store), "add-quality", "--quality-data", '{"task_id": "t1", "quality_score": 0.9}'
    )

    assert status.returncode == 0 and json.loads(status.stdout).get("status") != "error"
    assert json.loads(added.stdout)["status"] == "success"
    assert AssessmentStorage(str(store)).store_assessment(assessment(80)) is True
    report = build_report(store)
    assert report["overview"]["total_assessments"] == 2


def test_assessment_storage_accepts_a_store_created_by_learning_engine(tmp_path):
    store = tmp_path / ".claude-patterns"
    LearningEngine(str(store))

    assert AssessmentStorage(str(store)).store_assessment(assessment(70)) is True

    history = json.loads((store / "quality_history.json").read_text(encoding="utf-8"))
    assert [a["overall_score"] for a in history["quality_assessments"]] == [70]
    assert LearningEngine(str(store)).get_status()["analytics"]["quality_assessments"] == 1
