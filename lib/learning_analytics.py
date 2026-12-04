#!/usr/bin/env python3
"""
Learning analytics report for the Autonomous Agent plugin.

Summarises what the plugin has stored about earlier tasks: patterns, quality
assessments, skill effectiveness and agent performance. It can print the
summary or export it as JSON or Markdown.

This script is read-only. It never creates or changes files in the pattern
store; the only file it writes is the one named by --output.

Data directory, in order of preference:
    1. --dir
    2. ${CLAUDE_PLUGIN_DATA}
    3. .claude-patterns/ in the current directory

Output is ASCII-only so it prints on Windows consoles using legacy code pages.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

TREND_POINTS = 20  # assessments shown in the quality trend
TREND_WINDOW = 10  # most recent assessments used to judge the direction
TREND_THRESHOLD = 2.0  # points of change that count as improving / declining
BAR_WIDTH = 30


def resolve_data_dir(cli_dir: Optional[str] = None) -> Path:
    """Return the pattern store directory without creating it."""
    if cli_dir:
        return Path(cli_dir)
    env_dir = os.environ.get("CLAUDE_PLUGIN_DATA")
    if env_dir:
        return Path(env_dir)
    return Path.cwd() / ".claude-patterns"


def _load_json(path: Path, warnings: List[str]) -> Any:
    """Load a JSON file. Missing files return None; broken files add a warning."""
    if not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        if not content.strip():
            return None
        return json.loads(content)
    except (OSError, ValueError) as e:
        warnings.append(f"Could not read {path.name}: {e}")
        return None


def _score(value: Any) -> Optional[float]:
    """Normalise a quality score to 0-100. Scores stored as 0.0-1.0 are scaled up."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if 0 <= value <= 1:
        return float(value) * 100
    return float(value)


def _parse_time(value: Any) -> Optional[datetime]:
    """Parse an ISO timestamp into a naive UTC datetime."""
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def _mean(values: List[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


def _first(*candidates: Any) -> Any:
    """Return the first candidate that is not None."""
    for candidate in candidates:
        if candidate is not None:
            return candidate
    return None


def _as_dict(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> List[Any]:
    return value if isinstance(value, list) else []


def _pattern_fields(pattern: Dict[str, Any]) -> Dict[str, Any]:
    """Read the fields we need from a pattern, whichever layout it was stored in."""
    execution = _as_dict(pattern.get("execution"))
    outcome = _as_dict(pattern.get("outcome"))
    context = _as_dict(pattern.get("context"))
    return {
        "task_type": pattern.get("task_type") or "unknown",
        "quality": _score(
            _first(pattern.get("quality_score"), outcome.get("quality_score"), context.get("quality_score"))
        ),
        "success": _first(pattern.get("success"), outcome.get("success")),
        "skills": _as_list(
            _first(pattern.get("skills_used"), pattern.get("skills_loaded"), execution.get("skills_used"))
        ),
        "agents": _as_list(
            _first(
                pattern.get("agents_delegated"),
                pattern.get("agents_used"),
                execution.get("agents_delegated"),
            )
        ),
        "time": _parse_time(_first(pattern.get("timestamp"), pattern.get("created_at"))),
    }


def _load_patterns(data_dir: Path, warnings: List[str]) -> List[Dict[str, Any]]:
    """Load patterns from patterns.json, or from unified_data.json if that is empty."""
    for filename in ("patterns.json", "unified_data.json"):
        data = _load_json(data_dir / filename, warnings)
        patterns = data if isinstance(data, list) else _as_dict(data).get("patterns")
        patterns = [p for p in _as_list(patterns) if isinstance(p, dict)]
        if patterns:
            return patterns
    return []


def _group_stats(rows: List[Dict[str, Any]], key: str) -> List[Dict[str, Any]]:
    """Count uses, success rate and average quality for each skill or agent."""
    groups: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        for name in row[key]:
            if not isinstance(name, str):
                continue
            group = groups.setdefault(name, {"quality": [], "success": [], "uses": 0})
            group["uses"] += 1
            if row["quality"] is not None:
                group["quality"].append(row["quality"])
            if isinstance(row["success"], bool):
                group["success"].append(row["success"])
    result = []
    for name, group in groups.items():
        successes = group["success"]
        result.append(
            {
                "name": name,
                "uses": group["uses"],
                "success_rate": 100 * sum(successes) / len(successes) if successes else None,
                "average_quality": _mean(group["quality"]),
            }
        )
    return sorted(result, key=lambda item: (-item["uses"], item["name"]))


def _skills_from_metrics(metrics: Any) -> List[Dict[str, Any]]:
    result = []
    for name, entry in _as_dict(_as_dict(metrics).get("skill_effectiveness")).items():
        entry = _as_dict(entry)
        result.append(
            {
                "name": name,
                "uses": entry.get("total_uses") or 0,
                "success_rate": _score(entry.get("success_rate")),
                "average_quality": _score(entry.get("avg_contribution_score")),
            }
        )
    return sorted(result, key=lambda item: (-item["uses"], item["name"]))


def _agents_from_metrics(metrics: Any) -> List[Dict[str, Any]]:
    result = []
    for name, entry in _as_dict(_as_dict(metrics).get("agent_performance")).items():
        entry = _as_dict(entry)
        total = entry.get("total_tasks") or 0
        successful = entry.get("successful_tasks")
        success_rate = 100 * successful / total if total and isinstance(successful, (int, float)) else None
        result.append(
            {
                "name": name,
                "uses": total,
                "success_rate": success_rate,
                "average_quality": _score(entry.get("avg_quality_score")),
            }
        )
    return sorted(result, key=lambda item: (-item["uses"], item["name"]))


def _trend(scores: List[float]) -> Dict[str, Any]:
    """Compare the older and newer half of the most recent assessments."""
    recent = scores[-TREND_WINDOW:]
    if len(recent) < 4:
        return {"direction": "not enough data", "change": None}
    half = len(recent) // 2
    change = _mean(recent[half:]) - _mean(recent[:half])
    if change > TREND_THRESHOLD:
        direction = "improving"
    elif change < -TREND_THRESHOLD:
        direction = "declining"
    else:
        direction = "stable"
    return {"direction": direction, "change": round(change, 1)}


def _insights(report: Dict[str, Any]) -> List[str]:
    overview = report["overview"]
    insights = []
    if not report["has_data"]:
        return ["No learning data yet. Run /learn:init, then /analyze:quality or any task, to start collecting it."]

    trend = report["trend"]
    if trend["change"] is not None:
        insights.append(
            f"Quality is {trend['direction']} ({trend['change']:+.1f} points over the last "
            f"{min(TREND_WINDOW, overview['total_assessments'])} assessments)."
        )
    if overview["pass_rate"] is not None and overview["pass_rate"] < 80:
        insights.append(f"Only {overview['pass_rate']:.0f}% of quality assessments passed.")

    proven = [s for s in report["skills"] if s["uses"] >= 3 and s["average_quality"] is not None]
    if proven:
        best = max(proven, key=lambda s: s["average_quality"])
        insights.append(f"Most effective skill: {best['name']} ({best['average_quality']:.0f}/100 over {best['uses']} uses).")

    weak = [
        t for t in report["task_types"] if t["count"] >= 2 and t["average_quality"] is not None and t["average_quality"] < 70
    ]
    for task in weak[:2]:
        insights.append(f"Task type '{task['name']}' averages {task['average_quality']:.0f}/100, below the 70 threshold.")

    if overview["total_patterns"] and not overview["patterns_last_30_days"]:
        insights.append("No patterns were stored in the last 30 days.")
    if not insights:
        insights.append("Not enough history yet for trend insights. They appear after a few more tasks.")
    return insights


def build_report(data_dir: Path, now: Optional[datetime] = None) -> Dict[str, Any]:
    """Collect all analytics for the given pattern store directory."""
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    warnings: List[str] = []

    rows = [_pattern_fields(p) for p in _load_patterns(data_dir, warnings)]
    history = _as_dict(_load_json(data_dir / "quality_history.json", warnings))
    skill_metrics = _load_json(data_dir / "skill_metrics.json", warnings)
    agent_metrics = _load_json(data_dir / "agent_metrics.json", warnings)

    assessments = []
    for entry in _as_list(history.get("quality_assessments")):
        entry = _as_dict(entry)
        score = _score(entry.get("overall_score"))
        if score is None:
            continue
        assessments.append(
            {
                "time": _parse_time(entry.get("timestamp")),
                "score": score,
                "task_type": entry.get("task_type") or "unknown",
                "passed": entry.get("pass"),
            }
        )
    assessments.sort(key=lambda a: a["time"] or datetime.min)

    qualities = [r["quality"] for r in rows if r["quality"] is not None]
    outcomes = [r["success"] for r in rows if isinstance(r["success"], bool)]
    passes = [a["passed"] for a in assessments if isinstance(a["passed"], bool)]
    scores = [a["score"] for a in assessments]

    task_groups: Dict[str, List[Optional[float]]] = {}
    for row in rows:
        task_groups.setdefault(row["task_type"], []).append(row["quality"])
    task_types = [
        {"name": name, "count": len(values), "average_quality": _mean([v for v in values if v is not None])}
        for name, values in task_groups.items()
    ]
    task_types.sort(key=lambda item: (-item["count"], item["name"]))

    report = {
        "generated": now.isoformat(timespec="seconds"),
        "data_dir": str(data_dir),
        "has_data": bool(rows or assessments),
        "warnings": warnings,
        "overview": {
            "total_patterns": len(rows),
            "average_quality": _mean(qualities),
            "success_rate": 100 * sum(outcomes) / len(outcomes) if outcomes else None,
            "patterns_last_7_days": sum(1 for r in rows if r["time"] and now - r["time"] <= timedelta(days=7)),
            "patterns_last_30_days": sum(1 for r in rows if r["time"] and now - r["time"] <= timedelta(days=30)),
            "total_assessments": len(assessments),
            "average_assessment_score": _mean(scores),
            "pass_rate": 100 * sum(passes) / len(passes) if passes else None,
        },
        "quality_trend": [
            {
                "date": a["time"].date().isoformat() if a["time"] else "unknown",
                "score": round(a["score"], 1),
                "task_type": a["task_type"],
            }
            for a in assessments[-TREND_POINTS:]
        ],
        "trend": _trend(scores),
        "task_types": task_types,
        "skills": _skills_from_metrics(skill_metrics) or _group_stats(rows, "skills"),
        "agents": _agents_from_metrics(agent_metrics) or _group_stats(rows, "agents"),
    }
    report["insights"] = _insights(report)
    return report


def _fmt(value: Optional[float], suffix: str = "") -> str:
    return "n/a" if value is None else f"{value:.1f}{suffix}"


def _overview_lines(report: Dict[str, Any]) -> List[List[str]]:
    overview = report["overview"]
    return [
        ["Patterns stored", str(overview["total_patterns"])],
        ["Average pattern quality", _fmt(overview["average_quality"], "/100")],
        ["Task success rate", _fmt(overview["success_rate"], "%")],
        ["Patterns in last 7 days", str(overview["patterns_last_7_days"])],
        ["Patterns in last 30 days", str(overview["patterns_last_30_days"])],
        ["Quality assessments", str(overview["total_assessments"])],
        ["Average assessment score", _fmt(overview["average_assessment_score"], "/100")],
        ["Assessment pass rate", _fmt(overview["pass_rate"], "%")],
        ["Quality trend", report["trend"]["direction"]],
    ]


def render_text(report: Dict[str, Any], limit: int = 10) -> str:
    """Render the report for a terminal, ASCII only."""
    line = "=" * 72
    out = [line, "  LEARNING ANALYTICS", line, f"  Data directory: {report['data_dir']}", f"  Generated:      {report['generated']}", ""]

    out.append("OVERVIEW")
    out.extend(f"  {label + ':':<28}{value}" for label, value in _overview_lines(report))

    if report["quality_trend"]:
        out += ["", f"QUALITY TREND (last {len(report['quality_trend'])} assessments)"]
        for point in report["quality_trend"]:
            bar = "#" * max(0, min(BAR_WIDTH, round(point["score"] / 100 * BAR_WIDTH)))
            out.append(f"  {point['date']:<11}{point['score']:>6.1f}  {bar}")

    for title, key, noun in (("TOP SKILLS", "skills", "uses"), ("TOP AGENTS", "agents", "tasks")):
        if report[key]:
            out += ["", title, f"  {'name':<34}{noun:>6}{'success':>10}{'quality':>10}"]
            for item in report[key][:limit]:
                out.append(
                    f"  {item['name'][:33]:<34}{item['uses']:>6}"
                    f"{_fmt(item['success_rate'], '%'):>10}{_fmt(item['average_quality']):>10}"
                )

    if report["task_types"]:
        out += ["", "TASK TYPES", f"  {'name':<34}{'count':>6}{'quality':>10}"]
        for item in report["task_types"][:limit]:
            out.append(f"  {item['name'][:33]:<34}{item['count']:>6}{_fmt(item['average_quality']):>10}")

    out += ["", "INSIGHTS"]
    out.extend(f"  - {text}" for text in report["insights"])
    if report["warnings"]:
        out += ["", "WARNINGS"]
        out.extend(f"  [WARN] {text}" for text in report["warnings"])
    out.append(line)
    return "\n".join(out)


def render_markdown(report: Dict[str, Any]) -> str:
    """Render the full report as Markdown."""
    out = ["# Learning analytics", "", f"- Data directory: `{report['data_dir']}`", f"- Generated: {report['generated']}", ""]

    out += ["## Overview", "", "| Metric | Value |", "|---|---|"]
    out.extend(f"| {label} | {value} |" for label, value in _overview_lines(report))

    if report["quality_trend"]:
        out += ["", "## Quality trend", "", "| Date | Score | Task type |", "|---|---|---|"]
        out.extend(f"| {p['date']} | {p['score']:.1f} | {p['task_type']} |" for p in report["quality_trend"])

    for title, key, noun in (("Skills", "skills", "Uses"), ("Agents", "agents", "Tasks")):
        if report[key]:
            out += ["", f"## {title}", "", f"| Name | {noun} | Success rate | Quality |", "|---|---|---|---|"]
            out.extend(
                f"| {i['name']} | {i['uses']} | {_fmt(i['success_rate'], '%')} | {_fmt(i['average_quality'])} |"
                for i in report[key]
            )

    if report["task_types"]:
        out += ["", "## Task types", "", "| Name | Count | Quality |", "|---|---|---|"]
        out.extend(f"| {i['name']} | {i['count']} | {_fmt(i['average_quality'])} |" for i in report["task_types"])

    out += ["", "## Insights", ""]
    out.extend(f"- {text}" for text in report["insights"])
    if report["warnings"]:
        out += ["", "## Warnings", ""]
        out.extend(f"- {text}" for text in report["warnings"])
    return "\n".join(out) + "\n"


def _write(path: str, content: str) -> None:
    target = Path(path)
    if target.parent != Path("."):
        target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main(argv: Optional[List[str]] = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--dir", help="Pattern store directory (default: $CLAUDE_PLUGIN_DATA or .claude-patterns)")

    parser = argparse.ArgumentParser(description="Learning analytics for the Autonomous Agent plugin")
    sub = parser.add_subparsers(dest="action")
    show = sub.add_parser("show", parents=[common], help="Print the analytics report")
    show.add_argument("--limit", type=int, default=10, help="Rows per table (default: 10)")
    export_json = sub.add_parser("export-json", parents=[common], help="Write the report as JSON")
    export_json.add_argument("--output", required=True, help="File to write")
    export_md = sub.add_parser("export-md", parents=[common], help="Write the report as Markdown")
    export_md.add_argument("--output", required=True, help="File to write")

    args = parser.parse_args(argv)
    action = args.action or "show"
    report = build_report(resolve_data_dir(getattr(args, "dir", None)))

    try:
        if action == "export-json":
            _write(args.output, json.dumps(report, indent=2) + "\n")
            print(f"[OK] Wrote {args.output}")
        elif action == "export-md":
            _write(args.output, render_markdown(report))
            print(f"[OK] Wrote {args.output}")
        else:
            print(render_text(report, limit=getattr(args, "limit", 10)))
    except OSError as e:
        print(f"[ERROR] Could not write {args.output}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
