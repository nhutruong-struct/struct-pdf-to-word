# Phase 4b. `REVIEW` lines — Opus 5.5, high

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.
Also needed: in `../reference/lessons.md` the lessons "One missing space usually means a pattern", the dash versus minus, and the errors that slipped through on TCVN 2737.

```bash
venv/bin/python qa/textdiff.py out_f.docx
```

The script filters noise itself; what is left is a list of `REVIEW p<page> … | SRC: … | OUT: … [r1a2b3c]` lines in `qa/out/textdiff.txt` (the screen shows the counts and the first lines). For **every** `REVIEW` line, look at that place in the source page and in `out.pdf`, then write one row in `qa/review_conclusions.tsv`.

**Look at sheets, not pages.**

```bash
venv/bin/python qa/reviewsheet.py out.pdf [--pages A-B]
```

writes `qa/rv00.png`, `qa/rv01.png`, …: 8 `REVIEW` places per image, the source crop on the left and the output crop on the right, each labelled with its id and pages. Open each sheet once and conclude its 8 lines. Only when a crop does not settle a line (a place not found, text cut at the crop edge), crop that region with `scripts/zoom.py`; open a whole page only for that line.

**`qa/review_conclusions.tsv`**: one row per `REVIEW` line, tab-separated: id, source page, verdict, reason. A first line `id	page	verdict	note` is allowed; lines starting with `#` are ignored.

```
r1a2b3c	23	noise	text inside Figure 5 (cropped image)
r4d5e6f	41	fixed	"(xem F.19)" lost at the end of 8.2.3, restored in src.txt
r7a8b9c	57	normalization	Cyrillic В25 -> Latin B25, listed in part (b)
r0d1e2f	88	deviation	merged cell of Table 9 cannot be built, listed in part (a)
```

| Verdict | Meaning |
|---|---|
| `noise` | Source and output show the same thing; the reason says why the script differs (text inside a figure, a "Bảng … (kết thúc)" line, subscripts read in another order…) |
| `fixed` | A real difference, fixed in `ex/src.txt` verbatim from the page image |
| `normalization` | A difference that is a normalization recorded in part (b) |
| `deviation` | A real difference that is not fixed: it must be in part (a) |

- Never skip one because it "looks like noise". Real noise is usually text inside figures, or a "Bảng … (kết thúc)" line.
- A real difference is fixed in `ex/src.txt`, verbatim from the page image, then rebuilt and finalized as in phase 4a; its line disappears or gets a new id, so conclude what the new run prints. Old rows can stay.
- One real difference usually means a pattern (`../reference/lessons.md`): sweep for the same pattern with `scripts/sweep.py` (dry run, then `--apply --select` the real hits) instead of editing line by line.
- **A long standard** is done in chunks cut by the number of `REVIEW` lines, about 100 per chunk, not by pages (TCVN 9386:2012 had 154 lines over 227 pages: 2 chunks), with `Pages: A-B` in the brief: only the `REVIEW` lines on those pages (`reviewsheet.py --pages A-B`), gate `qa/gate.py 4b --pages A-B`. A fix changes ids on other pages too, so the last chunk also runs `qa/gate.py 4b`.

Gate: `venv/bin/python qa/gate.py 4b` fails until every id printed by `textdiff.py` has a well-formed row (a work folder from before 2.6.0 may still have its conclusions in `HANDOFF.md`; those count too). `gate.py 4` runs 4a and 4b together.

At the end of phase 4b, write the 3-part report (a)(b)(c) into `HANDOFF.md` (the counts per verdict in the status line, not the rows), then move to phase 5 **in a new session**.
