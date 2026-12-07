# HANDOFF – <document number>

Every session reads this file before working and updates it before ending.
Full workflow: WORKFLOW.md in the struct-pdf-to-word plugin.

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
| 4b | Conclude every REVIEW line | Opus / high | | |
| 5 | Independent review (new session) | Opus / high | | |
| 6 | Deliver, file | Sonnet / low | | |

Long standards: one row per page-range chunk of phases 2, 3a, 3b and per review part, e.g. `2 (pages 7–66)`.

## Next step

## Conclusion for each REVIEW line of textdiff.py (phase 4b)
One line per REVIEW line, starting with its id; `qa/gate.py 4b` checks that every id is here.
Format: `- <id> p23 noise: text inside Figure 5` / `- <id> p41 real: "(xem F.19)" lost, fixed in src.txt`

## (a) Content deviations from the source

## (b) Deliberate normalizations awaiting the user's approval

## (c) Suspected errors in the source (noted only)

## Run decisions

## Lessons for the plugin
