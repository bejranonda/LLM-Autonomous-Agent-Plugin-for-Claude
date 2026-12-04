# lib/: Python scripts

The agents, skills and commands are Markdown. Some commands also run Python scripts from this folder, for example to store patterns, print analytics or start the dashboard. Commands call them as `python ${CLAUDE_PLUGIN_ROOT}/lib/<script>.py`.

## Requirements

- Python 3.10 or newer (the version CI tests)
- `pip install -r requirements.txt` from the plugin root installs everything the scripts use. Most scripts only need the standard library; `dashboard.py` needs Flask, and the validators need PyYAML.

If Python is missing, agents and skills that only give instructions still work. Commands that run a script tell you what is missing.

## Where data is stored

Scripts that read or write learning data take a directory option (`--dir`, `--storage-dir`, `--data-dir` or `--patterns-dir`, depending on the script). Commands pass `.claude-patterns`, a folder in your project. Without the option, `pattern_storage.py` and `learning_analytics.py` use `${CLAUDE_PLUGIN_DATA}` when it is set, and `.claude-patterns/` in the current directory otherwise.

## Shortcuts in bin/

When the plugin is enabled, Claude Code puts these wrappers on the `PATH` of its Bash tool:

| Command | Runs |
|---|---|
| `dashboard` | `dashboard.py` |
| `learning-analytics` | `learning_analytics.py` |
| `pattern-storage` | `pattern_storage.py` |
| `recommend` | `recommendation_engine.py` |

They use `python3` if it runs, otherwise `python`.

## Main scripts

### pattern_storage.py: learned patterns

```bash
python lib/pattern_storage.py --dir .claude-patterns init
python lib/pattern_storage.py --dir .claude-patterns stats
python lib/pattern_storage.py --dir .claude-patterns validate

python lib/pattern_storage.py --dir .claude-patterns store --pattern '{
  "task_type": "refactoring",
  "context": "authentication module security improvements",
  "skills_used": ["code-analysis", "quality-standards"],
  "approach": "Applied OWASP guidelines and refactored the auth flow",
  "quality_score": 0.92
}'

python lib/pattern_storage.py --dir .claude-patterns retrieve --context "authentication" --min-quality 0.8 --limit 5
python lib/pattern_storage.py --dir .claude-patterns update --pattern-id <id> --success
```

`store` needs `task_type`, `context`, `skills_used`, `approach` and `quality_score` (0.0 to 1.0). Reads and writes use file locking (`msvcrt` on Windows, `fcntl` elsewhere), so several agents can use the store at once.

### learning_analytics.py: what has been learned (`/learn:analytics`)

Read-only. Reports patterns, the quality trend, skill and agent effectiveness, task types and short insights.

```bash
python lib/learning_analytics.py show --dir .claude-patterns
python lib/learning_analytics.py export-md --output report.md --dir .claude-patterns
python lib/learning_analytics.py export-json --output report.json --dir .claude-patterns
```

### recommendation_engine.py: workflow recommendations (`/monitor:recommend`)

```bash
python lib/recommendation_engine.py --task "add JWT authentication" --dir .claude-patterns
python lib/recommendation_engine.py --task "add JWT authentication" --format json
```

### dashboard.py: browser dashboard (`/monitor:dashboard`)

```bash
python lib/dashboard.py --patterns-dir .claude-patterns            # http://127.0.0.1:5000
python lib/dashboard.py --port 8080 --no-browser
```

It listens on `127.0.0.1` unless you pass `--host`. If the port is taken it tries the next free one.

### Learning and performance tracking

These are mostly called by agents after a task:

| Script | What it tracks | Example |
|---|---|---|
| `learning_engine.py` | Pattern capture and quality assessments | `python lib/learning_engine.py --data-dir .claude-patterns status` |
| `agent_performance_tracker.py` | Results per agent | `python lib/agent_performance_tracker.py --action summary` |
| `group_performance_tracker.py` | Results per agent group (four-tier model) | `python lib/group_performance_tracker.py --action summary` |
| `agent_feedback_system.py` | Feedback between agents | `python lib/agent_feedback_system.py --action stats` |
| `user_preference_learner.py` | Your preferences, learned from approvals and rejections | `python lib/user_preference_learner.py --action summary` |
| `assessment_storage.py` | Scores from commands, for the dashboard | `python lib/assessment_storage.py --command analyze-quality --score 88` |

### Validation

| Script | What it checks |
|---|---|
| `validate-claude-plugin.py` | This plugin: manifest, version sync with `marketplace.json`, frontmatter, and that every script a component runs exists. CI runs it. |
| `claude_plugin_validator.py` | Any Claude Code plugin, used by `/validate:plugin`. `--dir PATH`, `--strict` |
| `web_page_validator.py` | A web page in a headless browser, used by `/validate:web`. Needs Selenium or Playwright. |
| `quality_control_check.py` | Scores this repository: syntax, structure, documentation, patterns |

See [VALIDATION_README.md](VALIDATION_README.md) for details.

### Other

- `web_search_fallback.py` (and `.sh`): web search without the WebSearch tool, `python lib/web_search_fallback.py "query" -n 5 -t json`
- `exec_plugin_script.py`: finds the plugin folder and runs a script from it, `python lib/exec_plugin_script.py <script>.py [args]`
- `plugin_path_resolver.py`: the path lookup used by `exec_plugin_script.py`

Every script prints its options with `--help`.

## Writing a script

- Print ASCII only (`[OK]`, `[WARN]`, `[ERROR]`). Emoji raise `UnicodeEncodeError` on Windows consoles.
- Take the data directory as an option, never a hard-coded path.
- Add tests in `tests/unit/` and run `pytest`, `ruff check lib/ tests/` and `python lib/validate-claude-plugin.py`.
- If a command, agent or skill runs the script, reference it as `${CLAUDE_PLUGIN_ROOT}/lib/<script>.py`. The validator then checks that it exists.
