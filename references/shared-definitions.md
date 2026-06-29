# Shared Definitions

This document is the **single source of truth** for concepts and protocols that
appear across multiple superspec files (commands, templates, SKILL.md, workflow
guide). Other files reference this document instead of duplicating the content.

---

## Superpowers Detection

Superspec checks for superpowers skills at these paths, in order of precedence:

1. **Project-local**: `$PROJECT_DIR/.agents/skills/{skill-name}/SKILL.md`
2. **User-global**: `~/.agents/skills/{skill-name}/SKILL.md`

A skill is **available** if its `SKILL.md` file exists at either path.
Project-local takes precedence over user-global.

### Detection Steps

1. Determine the skill name from the [Skill Mapping](#skill-mapping)
2. Check project-local path first
3. If not found, check user-global path
4. If found: log `"Found {skill-name} at {path}"` and proceed with enhanced mode
5. If not found: log `"Superpowers {skill-name} not detected, using built-in fallback"`
   and proceed with fallback mode

### Skill Mapping

| Superspec Command | Superpowers Skill Name | Skill Directory |
|-------------------|------------------------|-----------------|
| `/speckit.superspec.brainstorm` | `brainstorming` | `brainstorming/` |
| `/speckit.superspec.tasks` | `writing-plans` | `writing-plans/` |
| `/speckit.superspec.execute` | `executing-plans` | `executing-plans/` |
| `/speckit.superspec.execute` | `subagent-driven-development` | `subagent-driven-development/` |
| `/speckit.superspec.execute` | `test-driven-development` | `test-driven-development/` |
| `/speckit.superspec.review` | `requesting-code-review` | `requesting-code-review/` |

---

## Execution Markers

Tasks in `tasks.md` carry markers that control how `/speckit.superspec.execute`
processes them:

| Marker | Meaning | Behavior |
|--------|---------|----------|
| `[P]` | Parallel | Can run concurrently with other `[P]` tasks in the same phase (different files, no dependencies) |
| `[TDD]` | Test-Driven | Must follow RED-GREEN-REFACTOR: write test -> fail -> implement -> pass -> refactor |
| `[REVIEW]` | Review Gate | Pause for human code review before proceeding to next task |
| `[SUBAGENT]` | Subagent | Can be dispatched to a parallel subagent for concurrent execution |

**Story labels**: `[US1]`, `[US2]`, etc. map tasks to user stories for traceability.

### Execution Discipline by Marker

- **`[TDD]`**: Follow RED-GREEN-REFACTOR. If `test-driven-development` skill is
  available, read and follow its process. Otherwise: write test -> run (must fail)
  -> implement -> run (must pass) -> refactor if needed.
- **`[SUBAGENT]`**: If `subagent-driven-development` skill is available, dispatch
  to a subagent. Otherwise: implement sequentially in the current session.
- **`[REVIEW]`**: Pause execution. Present completed work to user. Wait for
  explicit approval before continuing.
- **`[P]`**: Launch parallel tasks where possible using the Task tool.

---

## Checkpoint Protocol

At every phase boundary the agent MUST:

1. Summarize what was completed in this phase
2. Run applicable tests
3. Report test results
4. Ask user: "Phase [N] complete. Proceed to Phase [N+1]?"
5. Only continue after **explicit** user approval

The agent must **never skip** a phase checkpoint and **never auto-approve**.
If the user requests changes, address them before proceeding.

---

## Built-in Review Dimensions

When no superpowers `requesting-code-review` skill is detected, the agent
applies these five review dimensions:

1. **Spec compliance**: Verify each acceptance scenario from the spec is
   implemented and can be demonstrated
2. **Edge case coverage**: Verify brainstormed edge cases are handled
3. **Constitution compliance**: Verify all governance principles are respected
4. **Code quality**: Check for correctness, security issues, error handling,
   performance
5. **Test coverage**: Verify tests exist for critical paths

Report findings with confidence scores (0-100). Only report issues >= 80
confidence. Group by severity: Critical > Important > Suggestion.

---

## File Inference Fallback

When `progress.yml` does not exist, the agent infers phase progress from
which files are present:

| File / condition | Inferred phase |
|------------------|----------------|
| `spec.md` exists | specify is done |
| `spec.md` has Brainstorm Log entries | brainstorm was run at least once |
| `plan.md` exists | plan is done |
| `tasks.md` exists | tasks are done |
| `tasks.md` has `[x]` checkboxes | execute is in progress (count checked vs total) |

---

## progress.yml Schema

Each feature spec directory may contain a `progress.yml` file:

```yaml
feature: feature-name
created: 2026-04-22
current_phase: execute
phases:
  constitution: { status: done, updated: 2026-04-22 }
  specify:      { status: done, updated: 2026-04-22 }
  brainstorm:   { status: done, updated: 2026-04-22, sessions: 2 }
  plan:         { status: done, updated: 2026-04-22 }
  tasks:        { status: done, updated: 2026-04-22 }
  execute:      { status: in_progress, updated: 2026-04-22, current_task: T012, completed_tasks: 11, total_tasks: 19 }
  review:       { status: pending }
```

**Status values**: `pending`, `in_progress`, `done`, `skipped`

### When to Update

| Event | Update |
|-------|--------|
| Command starts | Set phase to `in_progress`, update timestamp |
| Command completes successfully | Set phase to `done`, update timestamp |
| Brainstorm session ends | Increment `sessions` counter |
| Task checkbox toggled during execute | Update `completed_tasks` and `current_task` |
| User explicitly skips a phase | Set phase to `skipped` |

If `progress.yml` does not exist when a command runs, create it with all
prior phases inferred as `done` based on existing files.

---

## superpowers.yml Schema

A project-level file `.specify/superpowers.yml` persists the superpowers
detection results:

```yaml
# .specify/superpowers.yml
last_checked: 2026-04-22T14:30:00
skills:
  brainstorming:
    detected: true
    path: ~/.agents/skills/brainstorming/SKILL.md
  writing-plans:
    detected: true
    path: ~/.agents/skills/writing-plans/SKILL.md
  executing-plans:
    detected: false
  subagent-driven-development:
    detected: false
  test-driven-development:
    detected: true
    path: .agents/skills/test-driven-development/SKILL.md
  requesting-code-review:
    detected: false
```

### When to Update

| Event | Action |
|-------|--------|
| `/speckit.constitution` (first run) | Create the file with full detection results |
| `/speckit.superspec.status` | Re-run detection, update the file |
| Any command that needs a superpowers skill | If the skill was previously `detected: false`, re-check once (user may have installed it) |
| User manually edits the file | Respect the manual override — do not overwrite |

### Why Persist

1. **Visibility**: Anyone reading `.specify/` can see which superpowers the project uses
2. **Auditability**: The `last_checked` timestamp shows when detection last ran
3. **Speed**: No need to check the filesystem on every command invocation
4. **Override**: Users can manually set `detected: true/false` to force behavior

---

## Resume Check Protocol

When ANY superspec command is invoked, the agent MUST first:

1. Check if `.specify/` directory exists
2. If yes, scan for `progress.yml` files in each spec directory
3. Read the most recent `progress.yml` to determine `current_phase`
4. Read `.specify/superpowers.yml` to determine which superpowers are available.
   If the file does not exist, run [Superpowers Detection](#superpowers-detection)
   and create it.
5. Report to user: "Detected existing progress for [feature]: [phase] is [status].
   Superpowers: [list detected skills]. Resuming from this point." or
   "No previous progress found, starting fresh."
6. For `in_progress` phases: re-read all existing artifacts for that phase and
   continue where the agent left off

### Phase-Specific Resume Behavior

| Phase | Resume Signal | Resume Behavior |
|-------|---------------|-----------------|
| `constitution` | `constitution.md` exists but incomplete | Re-read and ask about missing sections |
| `specify` | `spec.md` exists with `[NEEDS CLARIFICATION]` markers | Continue interview for unresolved items |
| `brainstorm` | `Brainstorm Log` has entries, `Open Questions` has `Open` items | Skip already-explored categories, continue from open questions |
| `plan` | `plan.md` exists with `NEEDS CLARIFICATION` fields | Fill in missing technical context |
| `tasks` | `tasks.md` exists | Verify completeness, add missing tasks |
| `execute` | `tasks.md` has mix of `[x]` and `[ ]` checkboxes | Skip completed tasks, resume from first unchecked task in current phase |
| `review` | Review checklist partially completed | Continue from unchecked review items |

Reading superpowers status during resume: the agent reads `superpowers.yml`
instead of re-detecting. If a skill was `detected: false` last time, the
command does a single re-check before falling back.
