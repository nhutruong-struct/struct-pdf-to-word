# Phase 2. Equations — Opus 5.5, high

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.
Also needed: `../reference/src-syntax.md` (`@EQ`, `@MATH`); in `../reference/lessons.md` the lessons on equation numbers and "Equations: pick the LaTeX that gives the right OMML".

- Retype **every** numbered equation in LaTeX into `ex/eqs.txt`, one line each as `key | (number) | LaTeX`, e.g.:
  ```
  p28_2 | (11) | W_{0}=0,0613V_{0}^{2}
  ```
  - In `src.txt`, put `@EQ key` where the equation goes. The key `pPAGE_INDEX` comes from `draft.md`.
  - Leave the number column empty for unnumbered equations.
  - Blank lines and lines starting with `#` are ignored. Only the first two `|` split a line, so the LaTeX may contain `|`.
- Typing conventions:
  - the decimal mark is a comma, as in the source;
  - lowercase words inside an equation are written `\text{khi}`;
  - thousands spacing is written `3\,600`.
- **Never trust extracted text for symbols.** PDFs use subset-embedded fonts and are often misread, e.g. `т` for `m`, `#` for the subscript `f`. Always look at the source image.
- Inline symbols in `src.txt` (`$W_{k}$`, `$z_{e}$`…) are checked against the source image too.
- Read the source with crops (`scripts/zoom.py src.pdf src.pdf <png> <page> x0 y0 x1 y1 [dpi]`, or the equation's rectangle in `ex/rects.json`), not whole pages: a crop at 150–200 dpi shows a subscript better than a page and costs far less.
- A long standard is done in chunks of about 60 source pages (`Pages: A-B` in the brief): only the equations on those pages, gate `qa/gate.py 2 --pages A-B`.

Gate:
1. Rebuild:
   ```bash
   venv/bin/python scripts/build.py out.docx && zsh scripts/finalize.sh out.docx out_f.docx out.pdf
   ```
2. Export the equation comparison images:
   ```bash
   venv/bin/python qa/eqsheet.py out.pdf
   ```
   Open **every** image `qa/eq*.png`, once each. Source on top, output below. Compare subscripts, exponents, fractions, roots, signs and equation numbers.
3. Check the Greek letter counts:
   ```bash
   venv/bin/python qa/greek.py out.pdf
   ```
   The counts are a pointer, not a proof: they cover the whole document, and Word math subscripts come out of `out.pdf` garbled, so a letter inside an equation can be counted wrong on either side. Look at the context of any difference with `qa/greekctx.py out_f.docx`; Greek letters inside equations are confirmed on the `eqsheet.py` images. The `φ+ϕ` row adds the two: Word's math font draws φ (U+03C6) and ϕ (U+03D5) the other way round from many source fonts, so check the **shape** on the images (lesson in `../reference/lessons.md`).
4. The number of equation numbers `(n)` in `out.pdf` equals the count recorded in phase 0.
