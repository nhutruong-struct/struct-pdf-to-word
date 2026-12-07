## What and why

<!-- What this changes and why. Link the issue: Fixes #… -->

## How it was tested

<!-- Document number and pages you ran it on (never attach the file), or the synthetic PDF used. Gate output if relevant. -->

## Checklist

- [ ] `python3 tools/validate.py` passes.
- [ ] Content stays verbatim; any new automatic content change is reported to part (b).
- [ ] `WORKFLOW.md` / `phases/` / `reference/` / `SKILL.md` / `README.md` updated if behaviour changed.
- [ ] `CHANGELOG.md`: a line under `## Unreleased` → `### Added`, `### Changed` or `### Fixed`.
- [ ] Release only: version bumped in the three manifests, `## Unreleased` renamed to `## X.Y.Z – YYYY-MM-DD`; the GitHub release notes are that section verbatim.
- [ ] No copyrighted document content in the diff.
