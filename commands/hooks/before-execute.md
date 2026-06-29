# Hook: before_implement

Runs before `/speckit.implement` starts. Suggests `/speckit.superspec.execute`
for TDD discipline and prerequisite verification.

## Checks

1. **Prerequisites**: Verify `tasks.md`, `plan.md`, and `spec.md` all exist
2. **TDD enforcement**: If constitution requires TDD and any `[TDD]` task exists,
   enforce [RED-GREEN-REFACTOR discipline](../../references/shared-definitions.md#execution-discipline-by-marker)
3. **Superpowers detection**: Run [detection](../../references/shared-definitions.md#superpowers-detection)
   for `executing-plans`, `subagent-driven-development`, and `test-driven-development`
   skills; update `.specify/superpowers.yml`
4. **Progress state**: Read `progress.yml` to determine resume point (if any)
   (see [progress.yml schema](../../references/shared-definitions.md#progressyml-schema))

## Gate

If any prerequisite is missing, abort with guidance on which command to run first.
