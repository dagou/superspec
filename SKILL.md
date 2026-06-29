---
name: superspec
description: >-
  Orchestrates specification-driven development by combining spec-kit project
  governance (constitution, specs, plans, tasks) with obra/superpowers
  capabilities (brainstorming, writing-plans, TDD, subagent-driven-development,
  code-review). Use when the user wants to create project constitutions, write
  feature specifications, brainstorm edge cases, plan implementations, decompose
  tasks, execute with TDD discipline, or request code reviews within a structured
  development workflow.
description_zh: >-
  通过结合 spec-kit 项目治理（宪章、规格、计划、任务）与 obra/superpowers 能力
  （头脑风暴、计划编写、TDD、子代理驱动开发、代码审查）来编排规格驱动开发。
  当用户需要创建项目宪章、编写功能规格、头脑风暴边界情况、规划实现方案、
  拆解任务、以 TDD 纪律执行开发或请求代码审查时使用。
---

# Superspec

Superspec unifies [spec-kit](https://github.com/github/spec-kit) specification-driven
development with [obra/superpowers](https://github.com/obra/superpowers) agent
capabilities into a single workflow. Spec-kit provides the document structure and
governance; superpowers provides deep clarification, task decomposition, and
engineering execution discipline.

![AI-Powered: End-to-End Development Workflow (SDD)](assets/workflow-overview-en.png)

## Prerequisites

**Required**: None. Superspec works standalone with built-in fallback protocols.

**Optional (enhanced)**: Install [obra/superpowers](https://github.com/obra/superpowers)
skills to `~/.agents/skills/` or `.agents/skills/` for richer brainstorming,
planning, and execution capabilities. See [superpowers-bridge.md](references/superpowers-bridge.md)
for detection and integration details.

## Project Structure

When initialized, superspec relies on spec-kit's two top-level directories
at the project root: `.specify/` for tool metadata and `specs/` for feature
artifacts.

```
your-project/
├── .specify/
│   ├── memory/
│   │   └── constitution.md      # Project governance principles
│   ├── superpowers.yml          # Superpowers detection status (auto-managed)
│   └── templates/               # Document templates (copied on init)
└── specs/
    └── NNN-feature-name/
        ├── spec.md              # Feature specification
        ├── plan.md              # Implementation plan
        ├── tasks.md             # Task breakdown
        ├── progress.yml         # Phase progress tracker (auto-managed)
        └── checklist-*.md       # Generated checklists
```

## Commands

| Command | Purpose |
|---------|---------|
| `/speckit.superspec.status` | Show current progress and suggest next step (resumable) |
| `/speckit.constitution` | Create or update project governance principles |
| `/speckit.specify` | Create a feature specification with user stories |
| `/speckit.superspec.brainstorm` | Deep-dive edge cases and refine a spec document |
| `/speckit.plan` | Create a technical implementation plan |
| `/speckit.superspec.tasks` | Generate a phased task breakdown |
| `/speckit.superspec.execute` | Orchestrate implementation with TDD + subagents |
| `/speckit.superspec.review` | Run code review against spec requirements |
| `/speckit.checklist` | Generate a contextual checklist |

---

## Session Resumability

Superspec is designed to be **fully resumable across sessions**. All state is persisted
in the `.specify/` directory as markdown files. When a session is interrupted (agent
timeout, user leaves, CLI crash), no progress is lost.

### Progress Tracking

Each feature spec directory contains a `progress.yml` file that records phase
status. See [shared-definitions.md](references/shared-definitions.md#progressyml-schema)
for the full schema, status values, and update rules.

Every command updates `progress.yml` when it starts (`in_progress`) and finishes (`done`).

### Superpowers Status Tracking

A project-level file `.specify/superpowers.yml` records which superpowers skills
are available. See [shared-definitions.md](references/shared-definitions.md#superpowersyml-schema)
for the full schema, update triggers, and rationale.

This makes the superpowers integration **visible in the project docs**
and **persistent across sessions** — no need to re-detect on every command.

### Resume Protocol

See [shared-definitions.md](references/shared-definitions.md#resume-check-protocol)
for the full resume check protocol and phase-specific resume behavior.

When ANY superspec command is invoked, the agent MUST first run the resume check
(scan `.specify/`, read `progress.yml`, read `superpowers.yml`, report to user,
then resume from the detected point).

See the [phase-specific resume table](references/shared-definitions.md#phase-specific-resume-behavior)
for resume signals and behavior per phase.

---

## `/speckit.superspec.status`

**Input**: Optional spec number or "all" via `$ARGUMENTS`. Defaults to showing all features.
**Output**: Progress report printed to user.

**Process**:
1. Scan `.specify/` directory structure
2. Check if `constitution.md` exists
3. **Run superpowers detection** using the
   [detection logic](references/shared-definitions.md#superpowers-detection).
   Update `.specify/superpowers.yml` with current results.
4. For each spec directory, read `progress.yml` or use the
   [file inference fallback](references/shared-definitions.md#file-inference-fallback)
5. Display a status summary (see [commands/status.md](commands/status.md) for example output)
6. If no `.specify/` exists, suggest: "No superspec project found. Run
   `/speckit.constitution` to get started."

---

## `/speckit.constitution`

**Input**: Project name and optional description via `$ARGUMENTS`.
**Output**: `.specify/memory/constitution.md`

**Process**:
1. Create `.specify/` directory structure if it does not exist
2. Copy all files from this skill's `templates/` directory into `.specify/templates/`
3. Read the template at `.specify/templates/constitution-template.md`
4. Interview the user about core principles, technology stack, design system, quality gates
5. Generate `constitution.md` from template, filling in user responses
6. Write to `.specify/memory/constitution.md`

**Gate**: Constitution must exist before any other command can run.

---

## `/speckit.specify`

**Input**: Feature name and description via `$ARGUMENTS`.
**Output**: `specs/NNN-feature-name/spec.md`

**Process**:
1. Verify `.specify/memory/constitution.md` exists (abort with guidance if not)
2. Determine the next spec number NNN (scan existing `specs/` directories)
3. Read the template at `.specify/templates/spec-template.md`
4. Read the constitution to understand project principles and constraints
5. Interview the user about user scenarios, requirements, success criteria
6. Generate `spec.md` from template with user responses
7. Write to `specs/NNN-feature-name/spec.md`

**Next step suggestion**: Run `/speckit.superspec.brainstorm` on the new spec to discover edge cases.

---

## `/speckit.superspec.brainstorm`

**Input**: Path to a spec file (e.g., `specs/001-auth/spec.md`) and an optional
focus topic via `$ARGUMENTS`.
**Output**: Updated spec file with refined edge cases, resolved open questions, and
brainstorm log entries.

**Process**:
1. Read the target spec file
2. Read the constitution for project constraints
3. **Superpowers detection**: Check for `brainstorming` skill
   (see [shared-definitions.md](references/shared-definitions.md#superpowers-detection))
   - **If found**: Read the brainstorming SKILL.md and follow its questioning protocol,
     adapting all outputs to the target spec file
   - **If not found**: Use the built-in questioning protocol
     (see [workflow-guide.md](references/workflow-guide.md) Phase 2)
4. Ask questions **one at a time**, focusing on the five built-in categories
   (boundary conditions, error scenarios, scale, security, UX)
5. After each answer, update the spec's "Open Questions" section (mark resolved items)
6. When the user confirms the spec is ready, update the "Brainstorm Log" with a
   dated summary of insights discovered

**Iteration**: This command can be run multiple times on the same spec. Each session
appends to the brainstorm log.

---

## `/speckit.plan`

**Input**: Optional spec number or path via `$ARGUMENTS`. Defaults to the latest spec.
**Output**: `specs/NNN-feature-name/plan.md`

**Process**:
1. Read the target spec file and constitution
2. Read the template at `.specify/templates/plan-template.md`
3. Perform a **constitution check** — verify the plan aligns with all governance principles
4. Research the codebase to determine technical context (language, dependencies, storage,
   testing framework, project type)
5. Design the project structure and identify files to create or modify
6. Determine the **execution strategy**: which tasks need TDD, which support parallel
   subagent execution, where human checkpoints are needed
7. Generate `plan.md` from template
8. Write to `specs/NNN-feature-name/plan.md`

**Superpowers bridge**: If `writing-plans` skill is detected, read it and use its
blueprint generation process to enhance the plan's task structure section. See
[superpowers-bridge.md](references/superpowers-bridge.md).

---

## `/speckit.superspec.tasks`

**Input**: Optional spec number or path via `$ARGUMENTS`. Defaults to the latest spec.
**Output**: `specs/NNN-feature-name/tasks.md`

**Process**:
1. Read the spec, plan, and constitution for the target feature
2. Read the template at `.specify/templates/tasks-template.md`
3. **Superpowers detection**: Check for `writing-plans` skill
   (see [shared-definitions.md](references/shared-definitions.md#superpowers-detection))
   - **If found**: Read the writing-plans SKILL.md and follow its task decomposition
     process, adapting outputs to the tasks template structure
   - **If not found**: Decompose directly from the plan using the template
4. Organize tasks by phase: Setup → Foundational → User Stories (by priority) → Polish
5. Apply [execution markers](references/shared-definitions.md#execution-markers) to each task
6. Define phase dependencies and checkpoint gates
7. Write to `specs/NNN-feature-name/tasks.md`

---

## `/speckit.superspec.execute`

**Input**: Optional spec number or path via `$ARGUMENTS`. Defaults to the latest spec.
**Output**: Code changes in the project, updated task checkboxes.

**Process**:
1. Read the tasks file for the target feature
2. Read the plan and constitution for context
3. **Superpowers detection**: Check for `executing-plans`, `subagent-driven-development`,
   and `test-driven-development` skills
   (see [shared-definitions.md](references/shared-definitions.md#superpowers-detection))
4. Walk through tasks phase by phase, following the
   [execution discipline by marker](references/shared-definitions.md#execution-discipline-by-marker)
5. At each **phase checkpoint**, follow the
   [checkpoint protocol](references/shared-definitions.md#checkpoint-protocol)
6. Update task checkboxes in `tasks.md` as each task completes

**Human checkpoints**: The agent MUST follow the
[checkpoint protocol](references/shared-definitions.md#checkpoint-protocol).
Never skip a checkpoint.

---

## `/speckit.superspec.review`

**Input**: Optional scope (file paths or "all changes") via `$ARGUMENTS`.
**Output**: Review findings reported to user, optionally written to a checklist file.

**Process**:
1. Read the spec and plan for the feature being reviewed
2. **Superpowers detection**: Check for `requesting-code-review` skill
   (see [shared-definitions.md](references/shared-definitions.md#superpowers-detection))
   - **If found**: Read the skill and follow its pre-evaluation checklist and review
     dispatch protocol
   - **If not found**: Use the
     [built-in review dimensions](references/shared-definitions.md#built-in-review-dimensions)
3. Report findings with confidence scores (0-100, only report issues >= 80)
4. Group findings by severity: Critical > Important > Suggestion

---

## `/speckit.checklist`

**Input**: Checklist type and optional context via `$ARGUMENTS`.
**Output**: `specs/NNN-feature-name/checklist-{type}.md`

**Process**:
1. Read the template at `.specify/templates/checklist-template.md`
2. Read the spec, plan, and tasks for context
3. Generate a checklist appropriate to the requested type (e.g., "launch readiness",
   "security audit", "accessibility review", "code review")
4. Write to `specs/NNN-feature-name/checklist-{type}.md`

---

## Unified Workflow

The recommended end-to-end workflow:

```
Phase 0: /speckit.constitution     → Establish project governance
Phase 1: /speckit.specify          → Define feature requirements
Phase 2: /speckit.superspec.brainstorm       → Clarify edge cases (iterate)
Phase 3: /speckit.plan             → Design technical approach
Phase 4: /speckit.superspec.tasks            → Decompose into executable tasks
Phase 5: /speckit.superspec.execute          → Implement with TDD + subagents
Phase 6: /speckit.superspec.review           → Verify against spec
```

Each phase has an explicit **gate** — the agent verifies prerequisites before proceeding.
Run `/speckit.superspec.brainstorm` multiple times until the spec is solid. The user controls
when to advance to the next phase.

## Additional Resources

- Detailed phase-by-phase guide: [workflow-guide.md](references/workflow-guide.md)
- Superpowers integration details: [superpowers-bridge.md](references/superpowers-bridge.md)
- End-to-end example: [sample-workflow.md](examples/sample-workflow.md)
