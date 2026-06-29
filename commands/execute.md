# speckit.superspec.execute

Orchestrate implementation with TDD, subagents, and review gates.

## Usage

```
/speckit.superspec.execute [spec-number|spec-path]
```

## Process

1. Read the tasks file for the target feature
2. Read the plan and constitution for context
3. **Superpowers detection**: Check for `executing-plans`, `subagent-driven-development`,
   and `test-driven-development` skills
   (see [shared-definitions.md](../references/shared-definitions.md#superpowers-detection)
   for detection logic and paths)
4. Walk through tasks phase by phase, following the
   [execution discipline by marker](../references/shared-definitions.md#execution-discipline-by-marker)
5. At each **phase checkpoint**, follow the
   [checkpoint protocol](../references/shared-definitions.md#checkpoint-protocol)
6. Update task checkboxes in `tasks.md` as each task completes
7. Update `specs/NNN/progress.yml` with current execution state
   (see [progress.yml schema](../references/shared-definitions.md#progressyml-schema))

## Output

Code changes in the project, updated task checkboxes in `tasks.md`.

## Human Checkpoints

The agent MUST follow the [checkpoint protocol](../references/shared-definitions.md#checkpoint-protocol)
at every phase boundary. Never skip a checkpoint.

## Superpowers Adaptation

| Skill | Adaptation |
|-------|------------|
| `executing-plans` | Follow its batch processing protocol with human checkpoints |
| `subagent-driven-development` | Follow its dispatch protocol for `[SUBAGENT]` tasks |
| `test-driven-development` | Follow its RED-GREEN-REFACTOR discipline for `[TDD]` tasks |

If no superpowers are available, all three fall back to built-in sequential execution
with manual confirmation. See `references/superpowers-bridge.md` for full details.
