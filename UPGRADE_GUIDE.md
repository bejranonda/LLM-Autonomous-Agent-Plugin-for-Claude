# Upgrade Guide

## Upgrading to v8.5.x

### How to update

```bash
claude plugin marketplace update llm-autonomous-agent-plugin-for-claude
claude plugin update autonomous-agent@llm-autonomous-agent-plugin-for-claude
```

Restart Claude Code afterwards. Your `.claude-patterns/` data stays where it is.

### What you may notice

**Your main agent is no longer the orchestrator (v8.5.0).** Earlier versions set the orchestrator as the main agent for every session once the plugin was installed. Now the plugin only adds its commands, agents and skills. Slash commands still hand work to the orchestrator. To keep the old behavior, start Claude Code with:

```bash
claude --agent autonomous-agent:orchestrator
```

or add `"agent": "autonomous-agent:orchestrator"` to your `~/.claude/settings.json` or your project's `.claude/settings.json`.

**`bin/quality-check` is gone (v8.5.0).** It ran a script that had been deleted. Use `/analyze:quality` instead.

**`/learn:analytics`, `/monitor:recommend` and `/validate:plugin` work again.** `/learn:analytics` had no script behind it before v8.5.0. `/monitor:recommend` crashed for tasks without a clear complexity before v8.5.1. `/validate:plugin` counted only one of this plugin's commands before v8.5.1.

**Agent names have the plugin prefix.** If you call agents directly, use `autonomous-agent:orchestrator`, `autonomous-agent:code-analyzer` and so on. See [AGENT_USAGE_GUIDE.md](AGENT_USAGE_GUIDE.md).

**Python 3.10 or newer is needed** for the scripts in `lib/`, along with the packages in `requirements.txt` (Flask, PyYAML, psutil).

### Data from older versions

`/learn:init` in versions before v8.5.1 wrote `quality_history.json` with a `history` key, which stopped quality assessments from being saved. v8.5.1 adds the missing keys the next time an assessment is stored; nothing in the file is removed. A file that `learning_engine.py` wrote as a plain list is read as before and saved in the shared shape when the next assessment is added. You don't need to do anything.

---

## Upgrading from v6.x to v7.0.0

The rest of this guide is kept for users of v6.x. Version numbers and commands below are those of v7.0.0.

### Overview

Version 7.0.0 introduces a revolutionary **four-tier group architecture** that separates analysis, decision-making, execution, and validation into specialized collaborative groups. This upgrade is **backward compatible** - your existing patterns and preferences are automatically migrated.

### What's New

#### Four-Tier Architecture

**Old (v6.x)**: Two-Tier
- Tier 1: Analysis & Recommendation
- Tier 2: Execution & Decision

**New (v7.0)**: Four-Tier Groups
- **Group 1** (Brain): Strategic Analysis & Intelligence
- **Group 2** (Council): Decision Making & Planning
- **Group 3** (Hand): Execution & Implementation
- **Group 4** (Guardian): Validation & Optimization

#### New Agents (5)

**Group 2 (NEW)**:
- `strategic-planner` - Master decision-maker
- `preference-coordinator` - User preference specialist

**Group 4 (NEW)**:
- `post-execution-validator` - Five-layer validation framework
- `performance-optimizer` - Performance analysis
- `continuous-improvement` - Improvement identification

#### New Learning Systems (6)

- `group_collaboration_system.py` - Inter-group communication tracking
- `group_performance_tracker.py` - Group-level metrics
- `inter_group_knowledge_transfer.py` - Knowledge sharing
- `group_specialization_learner.py` - Expertise profiling
- `decision_explainer.py` - Decision transparency (v7.1)
- `proactive_suggester.py` - Proactive suggestions (v7.1)

#### New Skills (2)

- `group-collaboration` - Inter-group communication patterns
- `decision-frameworks` - Decision-making methodologies

### Upgrade Steps

#### 1. Update Plugin

```bash
# If installed via marketplace
cd ~/.claude/plugins/marketplaces/LLM-Autonomous-Agent-Plugin-for-Claude
git pull origin main

# If cloned manually
cd path/to/AutonomousAgent
git pull origin main
```

#### 2. Automatic Migration

**No manual action required!** The system automatically:
- ✅ Migrates existing `.claude-patterns/` data
- ✅ Updates pattern database schema
- ✅ Converts two-tier feedback to four-tier structure
- ✅ Preserves all user preferences
- ✅ Maintains agent performance history

#### 3. Verify Installation

```bash
# Check version
cat .claude-plugin/plugin.json | grep version
# Should show: "version": "7.0.0"

# Test four-tier workflow
# Create a test project and run:
/analyze:project
```

### Breaking Changes

#### None! 🎉

Version 7.0.0 is **fully backward compatible** with v6.x:
- All existing slash commands work unchanged
- Pattern database automatically upgrades
- Agent performance data preserved
- User preferences maintained
- Two-tier agent references automatically mapped to four-tier groups

### What Happens to Existing Data?

#### Pattern Database (`.claude-patterns/patterns.json`)
- **Preserved**: All existing patterns retained
- **Enhanced**: New four-tier metadata added automatically
- **Backward Compatible**: Old patterns work with new architecture

#### Agent Performance (`.claude-patterns/agent_performance.json`)
- **Preserved**: All historical performance data retained
- **Migrated**: Agents automatically assigned to groups:
  - code-analyzer, security-auditor → Group 1
  - quality-controller, test-engineer → Group 3
- **Enhanced**: New group-level metrics added

#### User Preferences (`.claude-patterns/user_preferences.json`)
- **Preserved**: All learned preferences retained
- **Enhanced**: New preference categories added (decision-making, validation)

### New Features to Try

#### 1. Transparent Decisions

Decisions now come with comprehensive explanations:
```
Why this decision?
Why not alternatives?
Trade-offs considered
Confidence factors
User preference alignment
```

#### 2. Proactive Suggestions

The system now suggests improvements before you ask:
```
🎯 QUICK WIN: Fix security vulnerability in auth.py
Priority: 85/100
Effort: 0.5 hours
Impact: High
```

#### 3. Group Specialization

Groups automatically specialize based on task history:
```
Group 1 (Brain) excels at:
- Refactoring analysis (92% success)
- Security audits (95% success)

Group 3 (Hand) excels at:
- Test generation (88% success)
- Quality improvements (91% success)
```

#### 4. Five-Layer Validation

Every execution is now validated across 5 dimensions:
- Functional (30 pts) - Tests, runtime, behavior
- Quality (25 pts) - Standards, docs, patterns
- Performance (20 pts) - Speed, resources
- Integration (15 pts) - API contracts, database
- User Experience (10 pts) - Preference alignment

Threshold: 70/100 for GO decision

### Performance Improvements

#### Expected Quality Score Improvements

| Version | Quality Score | Iterations | Decision Accuracy |
|---------|--------------|------------|-------------------|
| v6.1 | 87/100 | 1.5 | 78% |
| v7.0 | 95/100 | 1.2 | 92% |

#### Why Quality Improves

1. **Better Analysis** (Group 1): Focused recommendations with confidence scores
2. **Smarter Decisions** (Group 2): User preferences integrated into every decision
3. **Efficient Execution** (Group 3): Clear plans reduce iterations
4. **Comprehensive Validation** (Group 4): Five-layer framework catches issues early

### Troubleshooting

#### Issue: "Agent not found" errors

**Cause**: Old references to two-tier structure

**Fix**: Automatic - orchestrator maps old references to new groups

#### Issue: Patterns not loading

**Cause**: Schema mismatch (rare)

**Fix**:
```bash
# Backup patterns
cp .claude-patterns/patterns.json .claude-patterns/patterns_backup.json

# Reset and re-learn
/learn:init
```

#### Issue: Performance data looks wrong

**Cause**: Migration in progress

**Fix**: Wait for 5-10 tasks to complete - system recalibrates automatically

### Getting Help

- **Documentation**: `docs/FOUR_TIER_ARCHITECTURE.md`
- **Examples**: `FOUR_TIER_SUMMARY.md`
- **Issues**: https://github.com/your-repo/issues
- **Command**: `/workspace:improve` - Get personalized suggestions

### Rollback (If Needed)

If you need to rollback to v6.1.1:

```bash
git checkout v6.1.1
```

**Note**: Pattern database will continue to work, but new v7.0 features won't be available.

### What's Next?

#### Coming in v7.1+ (Already Implemented!)

- ✅ **Decision Explainability**: Transparent reasoning for every decision
- ✅ **Proactive Suggestions**: System suggests improvements without being asked

#### Planned for v7.2+

- 📋 Dashboard visualization of four-tier workflow
- 📋 Real-time group performance monitoring
- 📋 Advanced group coordination patterns

#### Planned for v8.0+

- 🚀 Meta-learning: System learns about its own learning process
- 🚀 Predictive intelligence: Anticipates user needs
- 🚀 Self-optimization: Groups automatically optimize their own workflows

### Summary

✅ **Zero-effort upgrade** - Fully automatic migration
✅ **No breaking changes** - Complete backward compatibility
✅ **Immediate benefits** - Better quality, faster execution, smarter decisions
✅ **Future-proof** - Foundation for v7.1+ enhancements

**Upgrade now and experience the power of four-tier collaborative AI!**
