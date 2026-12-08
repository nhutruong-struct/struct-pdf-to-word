# Phase 4a. Build and automatic checks — Sonnet 5.5, high

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.
Also needed: `../reference/src-syntax.md`, `../reference/standard-json.md`; in `../reference/lessons.md` the TCVN 5574 lessons on layout options, patch scripts, lost spaces, dashes and Word's folder access.

```bash
venv/bin/python scripts/build.py out.docx && zsh scripts/finalize.sh out.docx out_f.docx out.pdf
```

`finalize.sh` drives Word:
1. open the file;
2. update the table of contents;
3. save the .docx;
4. export the PDF;
5. close the file.

On the first run Word asks for access to the folder ("Grant File Access"): allow it. If Word does not finish within 300 s (`FINALIZE_TIMEOUT`), `finalize.sh` stops with exit code 2 and says why: almost always a dialog Word is waiting on. Answer or close it in Word, then run it again. `WORD_DIR=<folder>` makes Word work in a folder it can already write to. Each run uses its own temporary file name, so two work folders can be finalized one after the other without closing each other's document.

Run the full set of checks (`venv/bin/python qa/gate.py 4a` runs them all except `tabwords.py`, `eqsheet.py` and `greek.py`). Each prints a count and its first problem lines; the full list is in `qa/out/<check>.txt`:

| Check | Command | Passes when |
|---|---|---|
| Spacing | `venv/bin/python qa/spacing.py out_f.docx` | `glued: 0`, or every line left checked by eye and listed under `gate_accept` `spacing` (for example a symbol times a variable, `R_bt b`). Lines with `[relation]`, `[paren]`, `[symbol]`, `[dash]` come from spacing rules: a relation sign without spaces, a word glued to "(" or ")", a word glued to a symbol or a prime, a dash glued to a word ("−theo"). Fix them in `src.txt` where the source image shows a space; a sweep for the same pattern (`scripts/sweep.py`) usually finds more |
| Characters | `venv/bin/python qa/charset.py out_f.docx` | `suspects: 0`, or every line left checked by eye and listed under `gate_accept` `charset` (as in phase 1) |
| Structure | `venv/bin/python qa/structure.py out_f.docx` | `differences 0` |
| Unjoined lines | `venv/bin/python qa/wraps.py` | `unjoined: 0`, or each pair checked and listed under `gate_accept` `wraps` (as in phase 1) |
| Equations | `qa/eqsheet.py out.pdf`, `qa/greek.py out.pdf` | As in phase 2 |
| Tables | `qa/tabcmp.py out_f.docx`, `qa/tabwords.py out_f.docx` | As in phase 3a |
| Figures | `gate.py 4a` | Every figure image present (phase 3b) |
| Layout | `scripts/pages.py` or `scripts/side2.py` at low resolution to skim pages, `scripts/zoom.py` for a closer look at one place | All table borders present, equation numbers right-aligned, no cropped figure, no stray blank page |

Spaces the build adds pass every check: `build.py` puts a space after ")", "," and "." before a letter and around a relation sign next to inline math, while `textdiff.py` ignores spaces and `spacing.py` only finds glued words. Compare these places by character geometry: count each pattern glued and spaced in `src.pdf` and in `out.pdf` (for example "(n)X" and "$k$ =1" forms; on TCVN 9386:2012 the build had spaced 664 "(1)P" the source prints glued). Where the source prints a pattern glued, list it under `no_space` in `standard.json` (`../reference/standard-json.md`) and rebuild; do not patch `out.docx`.

After any change to a `SYM` line, and for every symbol wider than about 1.5 cm, measure the gap between the symbol and its description in `out.pdf`: the symbol column is 2 cm, a longer symbol runs into the description (`../reference/lessons.md`, TCVN 9386:2012).

Phase 4a may run `qa/textdiff.py out_f.docx` to fix obvious losses it can see, but the conclusions on `REVIEW` lines belong to phase 4b.
