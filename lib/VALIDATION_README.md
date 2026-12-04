# Plugin validation

Two scripts validate Claude Code plugins. Both need PyYAML (`pip install pyyaml`, included in `requirements.txt`).

| Script | Validates | Used by |
|---|---|---|
| `validate-claude-plugin.py` | This plugin, before a release | CI, `lib/scripts/validate-plugin.sh` and `.bat` |
| `claude_plugin_validator.py` | Any plugin folder | `/validate:plugin` and the `claude-plugin-validator` agent |

Claude Code also has its own check: `claude plugin validate <path>`. Run it as well before publishing; it checks things these scripts don't, such as which hosts the plugin declares.

## validate-claude-plugin.py

Run it from the plugin root. It takes no options.

```bash
python lib/validate-claude-plugin.py
# or
./lib/scripts/validate-plugin.sh        # Linux and macOS
lib\scripts\validate-plugin.bat         # Windows
```

It checks:

- **Manifest**: `.claude-plugin/plugin.json` is valid JSON with `name`, `version` (x.y.z), `description` and `author`
- **Directory structure**: `.claude-plugin/` exists, and counts agents, skills, commands and `lib/` files
- **Marketplace sync**: the version listed in `.claude-plugin/marketplace.json` matches `plugin.json`
- **File formats**: every Markdown file with frontmatter has valid YAML
- **Script references**: every script that a command, agent, skill or `bin/` wrapper runs (`${CLAUDE_PLUGIN_ROOT}/lib/...`, `$ROOT/lib/...`, `'script': 'lib/...'`, or an interpreter on a relative path such as `python lib/...`) exists

Problems are either issues (minus 10 points each) or warnings (minus 2 points each). Any issue fails the run with exit code 1; otherwise the exit code is 0. A missing script is an issue, so CI fails when a component runs a script that doesn't exist.

## claude_plugin_validator.py

```bash
python lib/claude_plugin_validator.py --dir path/to/plugin
python lib/claude_plugin_validator.py --dir path/to/plugin --strict   # warnings fail too
```

It checks:

- **Manifest**: required fields, version format, description length, author, file size
- **Directory structure**: `agents/`, `skills/`, `commands/` (including category subfolders) and `lib/`
- **Frontmatter**: agents, skills and commands have valid YAML with `name` and `description`; skills should also have `version`
- **Encoding**: all text files are UTF-8
- **Cross-platform**: no characters in file names that Windows rejects, and no CRLF line endings in shell scripts (`*.sh`, `bin/`), which bash cannot run
- **Installation readiness**: the plugin can be installed as it is

It prints a score (100, minus 10 per issue and 2 per warning) and a summary.

| Exit code | Meaning |
|---|---|
| 0 | Passed (with `--strict`: no warnings either) |
| 1 | Issues found, or warnings with `--strict` |
| 2 | The validator itself crashed |

## In GitHub Actions

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: '3.10'
- run: pip install pyyaml
- run: python lib/validate-claude-plugin.py
```

This repository's [CI workflow](../.github/workflows/ci.yml) does the same after the tests and lint.

## Common problems

**`ModuleNotFoundError: No module named 'yaml'`**: run `pip install pyyaml`.

**`UnicodeEncodeError` on Windows**: a script printed a non-ASCII character. Scripts in `lib/` print ASCII only; set `PYTHONIOENCODING=utf-8` if you see this with other output.

**CRLF warnings for shell scripts on Windows**: Git converted line endings when checking out. This repository's `.gitattributes` keeps `*.sh` and `bin/*` as LF; for files checked out before it existed, delete them and run `git checkout -- <file>`.

**"runs lib/x.py, which does not exist"**: a command, agent or skill refers to a script that was renamed or removed. Fix the reference or add the script.

## Adding a check

Add a function to `validate-claude-plugin.py` that returns `(issues, warnings)` and call it from `main()`, or a method to `ClaudePluginValidator` that appends to `self.issues` and `self.warnings`. Add a test in `tests/unit/`.
