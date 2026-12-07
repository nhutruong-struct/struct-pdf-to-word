# HANDOFF – <document number>

Every session reads this file before working and updates it before ending. Keep it short: bulk data
lives in files (REVIEW conclusions in `qa/review_conclusions.tsv`, check output in `qa/out/`).
Workflow: WORKFLOW.md in the struct-pdf-to-word plugin (sections 1–3, then `phases/phase-<N>.md`).

## Source counts (recorded in phase 0)
- Pages:
- First body page:
- Numbered equations:
- Tables (not counting continuations):
- Figures:

## Status
| Phase | Work | Model / effort | Status | Date |
|---|---|---|---|---|
| 0 | Prepare | Sonnet / medium | | |
| 1 | Extraction, structure, spacing, characters | Sonnet / high | | |
| 2 | Equations | Opus / high | | |
| 3a | Tables | Opus / high | | |
| 3b | Figures | Sonnet / high | | |
| 4a | Build, automatic checks, layout | Sonnet / high | | |
| 4b | Conclude every REVIEW line (`qa/review_conclusions.tsv`) | Opus / high | | |
| 5 | Independent review (new session) | Opus / high | | |
| 6 | Deliver, file | Sonnet / low | | |

Long standards: one row per page-range chunk of phases 2, 3a, 3b, 4b and per review part, e.g. `2 (pages 7–66)`.
The Status cell holds the gate result and one line of MANUAL conclusions, e.g. `GATE 2: PASS; 214 equation images compared`.

## Continue here
A phase that stops before it is done (about 150 turns, or the brief says so) writes here: what is done,
what is left, the page reached and the exact next step. The next session starts from this; clear it when the phase is done.

## (a) Content deviations from the source

## (b) Deliberate normalizations awaiting the user's approval

## (c) Suspected errors in the source (noted only)

## Run decisions

## Lessons for the plugin

## Usage
Turns and tokens of each session or agent (`venv/bin/python qa/usage.py --handoff`).
