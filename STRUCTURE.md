# Autonomous Agent Plugin - Structure

This file describes what ships in the plugin. Counts are for v8.5.1.

## Directory Organization

```
<plugin-root>/
├── .claude-plugin/
│   ├── plugin.json                  # Plugin manifest (name, version, description, author)
│   └── marketplace.json             # Lets `claude plugin marketplace add` install from this repo
│
├── agents/                          # 36 agents, named autonomous-agent:<name>
│   ├── orchestrator.md              # Coordinates the four groups below
│   ├── [Group 1] analysis           # code-analyzer, security-auditor, performance-analytics, pr-reviewer, learning-engine
│   ├── [Group 2] decisions          # strategic-planner, preference-coordinator, smart-recommender
│   ├── [Group 3] execution          # quality-controller, test-engineer, documentation-generator, git-repository-manager, ...
│   ├── [Group 4] validation         # validation-controller, post-execution-validator, performance-optimizer, continuous-improvement
│   └── [Experimental]               # agi-architect, quantum-computing-integrator and 5 more; see AGENT_USAGE_GUIDE.md
│
├── skills/                          # 27 skills, one folder each with a SKILL.md
│   ├── pattern-learning/
│   ├── code-analysis/
│   ├── quality-standards/
│   ├── testing-strategies/
│   └── ...                          # full list: ls skills/
│
├── commands/                        # 41 slash commands
│   ├── analyze/                     # 7: project, quality, static, dependencies, explain, repository, groups
│   ├── debug/                       # 2: eval, gui
│   ├── design/                      # 2: audit, enhance
│   ├── dev/                         # 5: auto, commit, release, model-switch, pr-review
│   ├── evolve/                      # 1: transcendent
│   ├── learn/                       # 6: init, analytics, performance, predict, history, clone
│   ├── monitor/                     # 3: dashboard, groups, recommend
│   ├── research/                    # 1: search-smart
│   ├── validate/                    # 7: all, commands, fullstack, integrity, patterns, plugin, web
│   ├── workspace/                   # 6: organize, reports, improve, update-readme, update-about, distribution-ready
│   └── git-release-workflow.md      # /git-release-workflow
│
├── lib/                             # 61 Python scripts that commands and agents run
│   ├── pattern_storage.py           # .claude-patterns/ database (/learn:init)
│   ├── learning_analytics.py        # /learn:analytics
│   ├── recommendation_engine.py     # /monitor:recommend
│   ├── dashboard.py                 # /monitor:dashboard
│   ├── validate-claude-plugin.py    # Release checks for this plugin (CI)
│   ├── claude_plugin_validator.py   # /validate:plugin, for any plugin
│   ├── scripts/                     # validate-plugin.sh and .bat
│   └── ...                          # see lib/README.md
│
├── bin/                             # Added to the Bash tool's PATH while the plugin is enabled
│   ├── dashboard
│   ├── learning-analytics
│   ├── pattern-storage
│   └── recommend
│
├── tests/                           # pytest suite for lib/ (see TESTING.md)
├── scripts/                         # Manual demo and test scripts, not part of the pytest suite
├── docs/                            # Guides, architecture, release notes
├── config/                          # Optional extra test requirements
│
├── README.md                        # Overview and install
├── USAGE_GUIDE.md                   # Using the commands
├── AGENT_USAGE_GUIDE.md             # Calling agents directly
├── UPGRADE_GUIDE.md                 # Upgrading between versions
├── TESTING.md                       # Running and writing tests
├── STRUCTURE.md                     # This file
├── CLAUDE.md                        # Guidance for Claude Code when working on this repo
├── SECURITY.md                      # Reporting vulnerabilities
├── CHANGELOG.md                     # Version history
└── requirements.txt                 # Python packages the scripts need
```

Not shipped:

- `.claude-patterns/` is created in **your project** by `/learn:init` and the learning agents. It holds the pattern database, quality history and performance data.
- `patterns/autofix-patterns.json` is optional local seed data (gitignored). If present, `unified_parameter_storage.py` migrates it into `.claude-patterns/`.

## Component Overview

### Agents

| Agent | Purpose | Tools |
|-------|---------|-------|
| **orchestrator** | Analyzes a task, picks skills and agents, checks quality, stores what it learned | Task, Read, Write, Edit, Bash, Grep, Glob, TodoWrite |
| **code-analyzer** | Code structure, complexity and refactoring opportunities | Read, Grep, Glob, Bash |
| **quality-controller** | Runs tests and checks, fixes problems, scores quality | Read, Write, Edit, Bash, Grep, Glob |
| **background-task-manager** | Runs analysis in parallel with the main task | Task, Read, Grep, Glob, Bash |
| **test-engineer** | Writes and fixes tests | Read, Write, Edit, Bash, Grep, Glob |
| **documentation-generator** | Docstrings, API docs, READMEs | Read, Write, Edit, Grep, Glob |

All 36 are described in [docs/FOUR_TIER_ARCHITECTURE.md](docs/FOUR_TIER_ARCHITECTURE.md) and [AGENT_USAGE_GUIDE.md](AGENT_USAGE_GUIDE.md).

### Skills

| Skill | Purpose | Used By |
|-------|---------|---------|
| **pattern-learning** | Storing and finding patterns | orchestrator, learning-engine |
| **code-analysis** | Code analysis methods and metrics | code-analyzer, orchestrator |
| **quality-standards** | Quality benchmarks and standards | quality-controller, orchestrator |
| **testing-strategies** | Test design and coverage | test-engineer, quality-controller |
| **documentation-best-practices** | Documentation templates and standards | documentation-generator |

### Commands

| Command | Purpose | Runs |
|---------|---------|------|
| `/learn:init` | Create the pattern database in your project | `lib/pattern_storage.py init` |
| `/analyze:project` | Analyze the whole project | orchestrator, code-analyzer, background tasks |
| `/analyze:quality` | Score quality and fix what falls short | orchestrator, quality-controller |
| `/learn:analytics` | Report on what the plugin has learned | `lib/learning_analytics.py` |
| `/monitor:recommend` | Suggest an approach for a task | `lib/recommendation_engine.py` |
| `/monitor:dashboard` | Open the web dashboard | `lib/dashboard.py` |

All commands are listed in [USAGE_GUIDE.md](USAGE_GUIDE.md).

## Workflow Examples

### Example 1: Refactoring Task

```
User: "Refactor the authentication module"
    ↓
orchestrator
    ├─ Analyzes: refactoring + auth + Python
    ├─ Auto-loads: code-analysis, quality-standards, pattern-learning
    ├─ Checks patterns: Similar task found (95% success rate)
    └─ Decides: Use code-analyzer + background security scan
        ↓
    ┌───┴────────────────────┐
    ↓                        ↓
code-analyzer           background-task-manager
(main task)             (parallel)
    ├─ Structure analysis   ├─ Security scan
    ├─ Complexity check     └─ Dependency check
    └─ Refactoring plan
        ↓                        ↓
    Implementation       Background results
        ↓                        ↓
        └────────┬───────────────┘
                 ↓
        quality-controller
        (auto quality check)
        ├─ Tests: ✓ 100% passing
        ├─ Standards: ✓ 98%
        ├─ Docs: ✓ Complete
        └─ Score: 96/100 ✓
                 ↓
        Pattern storage
        (.claude-patterns/patterns.json)
                 ↓
        Return: Refactored code + quality report
```

### Example 2: Quality Check Below Threshold

```
User: "Check code quality"
    ↓
orchestrator → quality-controller
                 ↓
        Initial Assessment
        ├─ Tests: 45/50 (90%)
        ├─ Standards: 23 violations
        ├─ Docs: 60% coverage
        └─ Score: 68/100 ❌ (below 70)
                 ↓
        Auto-Correction Loop
        ├─ test-engineer: Fix 5 failing tests
        ├─ Auto-format: Fix 15 style violations
        └─ documentation-generator: Add 10 docstrings
                 ↓
        Re-Assessment
        ├─ Tests: 50/50 (100%)
        ├─ Standards: 8 violations (minor)
        ├─ Docs: 85% coverage
        └─ Score: 84/100 ✓
                 ↓
        Pattern storage + Report
```

## Autonomous Features Implemented

### ✓ Pattern Learning (Project Level)
- `.claude-patterns/patterns.json` - Pattern database
- Automatic pattern detection and storage
- Skill effectiveness tracking
- Task history logging

### ✓ Skill Auto-Selection
- Task type analysis
- Context extraction (language, framework)
- Pattern database queries
- Historical success matching
- Progressive disclosure loading

### ✓ Background Tasks
- Parallel execution via background-task-manager
- Non-blocking main workflow
- Security scanning
- Performance analysis
- Documentation updates
- Continuous monitoring

### ✓ Quality Control (All Options)
- Automated testing (run, analyze, fix)
- Standards validation (lint, format, naming)
- Documentation verification (coverage, completeness)
- Pattern adherence checking
- Auto-correction loop (iterate until quality ≥ 70)

### ✓ Autonomous Decision Making
- No human approval required for each step
- Self-directed workflow execution
- Agent delegation based on task analysis
- Quality self-assessment
- Pattern-based learning and improvement

## Quality Score System

```
Quality Score (0-100) =
  Tests Passing      (30 points) +
  Standards          (25 points) +
  Documentation      (20 points) +
  Pattern Adherence  (15 points) +
  Code Metrics       (10 points)

Threshold: 70/100
If score < 70: Auto-correction loop triggered
If score ≥ 70: Task marked complete
```

## Pattern Database Schema

Located at `.claude-patterns/patterns.json` in your project. `/learn:init` creates it as:

```json
{
  "version": "1.0",
  "patterns": [],
  "skill_effectiveness": {}
}
```

Each stored pattern (`lib/pattern_storage.py store`) needs `task_type`, `context`, `skills_used`, `approach` and `quality_score` (0 to 1). The script adds `pattern_id`, `timestamp`, `usage_count` and `success_rate`:

```json
{
  "pattern_id": "pattern_20261204_101500",
  "task_type": "refactoring",
  "context": "Refactor the Flask authentication module",
  "skills_used": ["code-analysis", "quality-standards"],
  "approach": "Split the module, then ran the tests",
  "quality_score": 0.96,
  "timestamp": "2026-12-04T10:15:00",
  "usage_count": 0,
  "success_rate": 1.0
}
```

## Usage Quick Start

1. **Install Plugin** (details in [docs/INSTALLATION.md](docs/INSTALLATION.md)):
   ```bash
   claude plugin marketplace add bejranonda/LLM-Autonomous-Agent-Plugin-for-Claude
   claude plugin install autonomous-agent@llm-autonomous-agent-plugin-for-claude
   ```

2. **Initialize Pattern Learning** (for new projects):
   ```
   /learn:init
   ```

3. **Use Autonomously**:
   ```
   "Refactor the authentication module"
   "Add tests for payment processing"
   "Improve code quality"
   ```

4. **Run Quality Checks**:
   ```
   /analyze:quality
   ```

5. **Analyze Project**:
   ```
   /analyze:project
   ```

6. **Workspace Organization**:
   ```
   /workspace:organize
   ```

## Integration Points

### Orchestrator ↔ Specialized Agents
- Orchestrator delegates based on task type
- Agents execute with focused expertise
- Results integrated by orchestrator

### Agents ↔ Skills
- Agents reference skills in system prompts
- Skills loaded via progressive disclosure
- Skills provide domain expertise

### Pattern Learning ↔ All Components
- All agents contribute to pattern database
- Orchestrator queries patterns for decisions
- Continuous improvement feedback loop

### Background Tasks ↔ Main Workflow
- Background tasks run in parallel
- Non-blocking execution
- Results integrated when available
- Critical findings interrupt workflow

## Brain-Hand Collaboration Model

**Brain (Orchestrator)**:
- Strategic planning
- Decision making
- Quality assessment
- Pattern learning

**Hand (Skills + Agents)**:
- Specialized execution
- Domain expertise
- Task completion
- Detailed work

**Result**: True autonomous operation without human intervention at each step.
