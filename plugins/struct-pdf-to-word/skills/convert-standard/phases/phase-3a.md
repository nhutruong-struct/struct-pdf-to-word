# Phase 3a. Tables — Opus 5.5, high

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.
Also needed: `../reference/src-syntax.md` (`@TABLE`, `@GRID`), `../reference/standard-json.md` (`table_fix`, `landscape_tables`, `gate_accept`); in `../reference/lessons.md` the lessons on table borders and `gate_accept`.

- **Tables that `tables.json` reads correctly:** use `@TABLE pPAGEtN`.
  - Fix misread cells with `table_fix` in `standard.json`, as `{"wrong text": "right text"}`.
- **Complex tables** (multi-level merged cells, math in cells, tables `tables.json` misreads badly): retype them as an `@GRID ... @ENDGRID` block (`../reference/src-syntax.md`).
- **Tables printed on landscape pages** (many columns): list their captions under `landscape_tables` in `standard.json` (`../reference/standard-json.md`). On a portrait page their cells break one character per line.
- **Empty source cells** stay empty.
- The same misread in many cells (a look-alike letter, a lost space) is fixed with `scripts/sweep.py`, which also sweeps `ex/tables.json`.

Gate (after rebuilding as in phase 2): `venv/bin/python qa/gate.py 3a`, which runs:
1. ```bash
   venv/bin/python qa/tabcmp.py out_f.docx
   ```
   Every table `OK` (the screen shows the `DIFF` lines and a count; every line is in `qa/out/tabcmp.txt`). `@GRID` tables report `src 0` because the machine cannot read them; compare them cell by cell by eye (`scripts/zoom.py` crops the same region from both PDFs). Each line ends with the table's source pages, which `--pages` uses.
2. Also run:
   ```bash
   venv/bin/python qa/tabwords.py out_f.docx
   ```
   No glued or misread words left in tables.
3. The table count equals the count recorded in phase 0.
