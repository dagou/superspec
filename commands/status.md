# speckit.superspec.status

Show current project progress, feature status, and superpowers detection results.

## Usage

```
/speckit.superspec.status [spec-number|all]
```

## Process

1. Scan `.specify/` directory structure
2. Check if `constitution.md` exists
3. **Run superpowers detection**: Check all skills using the
   [detection logic](../references/shared-definitions.md#superpowers-detection).
   Update `.specify/superpowers.yml` with current results
   (see [superpowers.yml schema](../references/shared-definitions.md#superpowersyml-schema))
4. For each spec directory, read `progress.yml` or use the
   [file inference fallback](../references/shared-definitions.md#file-inference-fallback)
5. Display a status summary:

```
Superspec Project Status
========================
Constitution: Done (2026-04-22)
Superpowers:  brainstorming (detected), writing-plans (not found)

Features:
  001-user-auth    [####------] execute (Phase 5/6) — T012/T019 tasks done
  002-photo-upload [##--------] brainstorm (Phase 2/6) — 2 open questions
  003-settings     [#---------] specify (Phase 1/6) — draft

Suggested next step: /speckit.superspec.execute 001
```

6. If no `.specify/` exists, suggest: "No superspec project found. Run
   `/speckit.constitution` to get started."

## File Inference Fallback

See [shared-definitions.md](../references/shared-definitions.md#file-inference-fallback)
for the full inference rules.

## Superpowers Detection

See [shared-definitions.md](../references/shared-definitions.md#superpowers-detection)
for detection paths and steps. Results are persisted to `.specify/superpowers.yml`
(see [superpowers.yml schema](../references/shared-definitions.md#superpowersyml-schema)).
See [superpowers-bridge.md](../references/superpowers-bridge.md) for adaptation details.
