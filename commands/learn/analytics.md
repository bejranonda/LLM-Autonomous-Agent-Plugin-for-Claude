---
name: learn:analytics
description: Display learning analytics with pattern progress, quality trend, and skill and agent effectiveness
delegates-to: autonomous-agent:orchestrator
---

# Learning Analytics

Show what the plugin has learned in this project so far:

- **Overview**: patterns stored, average quality, task success rate, recent activity
- **Quality trend**: the most recent quality assessments and whether quality is improving, stable or declining
- **Skills**: how often each skill was used, its success rate and quality
- **Agents**: how many tasks each agent handled, its success rate and quality
- **Task types**: how many tasks of each type were stored and their average quality
- **Insights**: short, rule-based observations from the data above

## Execution

Run the report and show its output to the user:

```bash
python ${CLAUDE_PLUGIN_ROOT}/lib/learning_analytics.py show --dir .claude-patterns
```

The script is read-only. It reads `patterns.json`, `quality_history.json`, `skill_metrics.json` and `agent_metrics.json` from the data directory and never changes them. Without `--dir` it uses `${CLAUDE_PLUGIN_DATA}`, then `.claude-patterns/` in the current directory.

If there is no data yet, the report says so. Tell the user to run `/learn:init` and then `/analyze:quality` or any task.

## Example Output

```
========================================================================
  LEARNING ANALYTICS
========================================================================
  Data directory: .claude-patterns
  Generated:      2026-01-31T12:00:00

OVERVIEW
  Patterns stored:            24
  Average pattern quality:    88.5/100
  Task success rate:          91.7%
  Patterns in last 7 days:    5
  Patterns in last 30 days:   14
  Quality assessments:        21
  Average assessment score:   92.8/100
  Assessment pass rate:       95.2%
  Quality trend:              improving

QUALITY TREND (last 5 assessments)
  2026-01-20   85.0  ##########################
  2026-01-22   88.0  ##########################
  2026-01-25   91.0  ###########################
  2026-01-28   94.0  ############################
  2026-01-30   97.0  #############################

TOP SKILLS
  name                                uses   success   quality
  quality-standards                      8     87.5%      89.5
  code-analysis                          4    100.0%      89.0

TOP AGENTS
  name                               tasks   success   quality
  validation-controller                  5     80.0%      88.4
  orchestrator                           2    100.0%      90.0

TASK TYPES
  name                               count   quality
  refactoring                           10      90.2
  bug_fix                                8      86.0

INSIGHTS
  - Quality is improving (+6.3 points over the last 10 assessments).
  - Most effective skill: quality-standards (90/100 over 8 uses).
========================================================================
```

## Options

| Option | What it does |
|---|---|
| `show` | Prints the report (default) |
| `show --limit 20` | Shows up to 20 rows per table instead of 10 |
| `export-json --output FILE` | Writes the full report as JSON |
| `export-md --output FILE` | Writes the full report as Markdown |
| `--dir DIR` | Reads the pattern store from `DIR` |

### Export as JSON

```bash
python ${CLAUDE_PLUGIN_ROOT}/lib/learning_analytics.py export-json --output .claude/reports/analytics.json --dir .claude-patterns
```

### Export as Markdown

```bash
python ${CLAUDE_PLUGIN_ROOT}/lib/learning_analytics.py export-md --output .claude/reports/analytics.md --dir .claude-patterns
```

## Interpretation Guide

### Quality scores

Scores are shown on a 0-100 scale. Scores stored as 0.0-1.0 are scaled up.

- **90-100**: Excellent
- **80-89**: Good
- **70-79**: Acceptable, some improvement needed
- **Below 70**: Needs attention. 70 is the plugin's quality threshold.

### Quality trend

The trend compares the older half and the newer half of the last 10 assessments:

- **improving**: the newer half is more than 2 points higher
- **declining**: the newer half is more than 2 points lower
- **stable**: the change is within 2 points
- **not enough data**: fewer than 4 assessments

### Skills and agents

When `skill_metrics.json` or `agent_metrics.json` exist, the tables use them. Otherwise the figures are counted from the stored patterns. `n/a` means the data does not record that value.

## Notes

- The insights are simple rules, not predictions. They need a few stored tasks before they say anything useful.
- For predictions and workflow suggestions, use `/learn:predict` and `/monitor:recommend`.
- For a browser view of the same data, use `/monitor:dashboard`.
