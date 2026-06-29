# speckit.superspec.review

Run code review against spec requirements using review skills.

## Usage

```
/speckit.superspec.review [scope]
```

**Scope**: Optional file paths, spec number, or "all changes". Defaults to the latest feature.

## Process

1. Read the spec and plan for the feature being reviewed
2. **Superpowers detection**: Check for `requesting-code-review` skill
   (see [shared-definitions.md](../references/shared-definitions.md#superpowers-detection)
   for detection logic and paths)
   - **If found**: Read the skill and follow its pre-evaluation checklist and review
     dispatch protocol
   - **If not found**: Use the
     [built-in review dimensions](../references/shared-definitions.md#built-in-review-dimensions)
3. Report findings with confidence scores (0-100, only report issues >= 80)
4. Group findings by severity: Critical > Important > Suggestion

## Output

Review findings reported to user. Optionally written to
`specs/NNN-feature-name/checklist-review.md`.

## Finding Format

Each finding includes:
- Clear description with confidence score
- File path and line reference
- Specific recommendation or fix suggestion

Findings below 80 confidence are suppressed to reduce noise.

## Superpowers Adaptation

When using the `requesting-code-review` skill, adapt its outputs:
- Add superspec-specific review dimensions: spec compliance, constitution compliance,
  brainstorm coverage
- Output location → report to user, optionally write to checklist file

See `references/superpowers-bridge.md` for full adaptation rules.
