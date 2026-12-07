# Workflow: converting a standard from PDF to Word (editorial copy)

Version 2.5 – 2026-12-07. Distilled from the conversions of **TCVN 2737:2023** and **TCVN 5574:2018**.

**Input:** a standard as a PDF with a text layer (a PDF exported from Word, not a scan).

**Output:**
- one clean .docx:
  - equations are real Word equations (OMML), not pictures;
  - tables are real Word tables with all borders;
  - figures are cropped from the source PDF at high resolution;
  - cover, header/footer and an automatic table of contents;
- one .pdf exported from that same Word file;
- a review report.

> **Rule number 1:** the format may change, but **wording, equations, tables, symbols and numbers must stay exactly as in the source**. A wrong standard is dangerous.
> So the workflow has two equally heavy halves: **building the file** and **checking it against the source**. The check must be done by a **different agent session**, never the one that built the file.

---

## 1. Phases at a glance

| Phase | Work | Model | Effort | Output | Gate (must pass before the next phase) |
|---|---|---|---|---|---|
| 0 | Prepare the work folder, fill `standard.json` | Sonnet 5.5 | medium | work folder, `standard.json`, `HANDOFF.md` | `setup.sh` finished, Word present, PDF has a text layer |
| 1 | Extract, clean, fix the structure of `src.txt` | Sonnet 5.5 | high | `ex/src.txt` with the right structure | `structure.py`: `differences 0` for both clause numbers and Table/Figure captions. `spacing.py` and `charset.py` on `out.docx`: nothing left, or each item checked and accepted |
| 2 | Equations: `eqs.txt` and inline symbols | **Opus 5.5** | high | `ex/eqs.txt` | Equation count matches. `eqsheet.py`: every equation matches the source image. `greek.py` matches |
| 3a | Tables | **Opus 5.5** | high | `@TABLE` / `@GRID` in `src.txt`, `table_fix` | `tabcmp.py` all tables `OK`, `@GRID` tables compared by eye. Empty cells stay empty |
| 3b | Figures | Sonnet 5.5 | high | `@FIG` in `src.txt`, `merge_figs`, `scale=` | Every figure image present, every figure compared with the source page |
| 4a | Build, run every automatic check, fix, layout | Sonnet 5.5 | high | `out_f.docx`, `out.pdf` | All automatic checks pass. Layout checked side by side |
| 4b | Conclude every `textdiff.py` `REVIEW` line against the source page image | **Opus 5.5** | high | conclusions in `HANDOFF.md` | Every `REVIEW` line has a conclusion, by its id, in `HANDOFF.md` |
| 5 | **Independent review** (new session) | **Opus 5.5** | high | `REVIEW_REPORT.md` (3 parts) | Part (a) is empty. Parts (b), (c) approved by the user |
| 6 | Deliver and file | Sonnet 5.5 | low | files in the standards library | User confirms |

Notes on model and effort:
- **Never lower the effort in phases 2, 3a, 4b, 5.** One wrong subscript or sign costs far more than the extra reasoning.
- **Why phases 3 and 4 have two halves.** Each half goes to the model that fits it. Tables (3a) need every number and sign read from the image (Opus); figures (3b) are mechanical cropping and merging (Sonnet). Phase 4a builds and fixes what the scripts find (Sonnet); phase 4b judges each `REVIEW` line against the page image (Opus). On TCVN 5574 a single Sonnet phase 4 passed its gate while the review still found 33 content deviations among the 356 `REVIEW` lines it had judged.
- Use xhigh/max effort only for an especially tangled equation page or table, not for a whole session.
- **Do not use Haiku** (or any small model) for this workflow.
- Switch the model in the app's model picker (or `/model` in the CLI) before starting a phase.
- **Other agents (Codex and others):** use your strongest reasoning model at high effort for phases 2, 3 and 5, and a solid mid-tier model for the rest.

Splitting into sessions:
- **One new session per phase.** Sessions are linked through the work folder and `HANDOFF.md`; a later session does not need the history of an earlier one.
  - A very long session (hundreds of turns) is expensive and tends to lose details to summarization.
- A short standard (under 40 pages) may combine phases 0+1 in one session and phases 2+3 (3a and 3b) in another.
- **A long standard (over about 80 pages) is split by page range**, so no session holds 170 pages of equations or tables at once:
  - phases 2, 3a and 3b run as consecutive sessions of about 60 source pages each, one after another (they all edit `ex/src.txt`). Each one runs its gate with `--pages A-B`; the last one also runs the gate without it;
  - phase 5 runs 2 or 3 reviewers **at the same time**, one per page range (they only read), each writing `REVIEW_REPORT.part<k>.md`; `qa/review_merge.py` merges them into `REVIEW_REPORT.md`.
- **Phase 5 is always its own session.** On TCVN 2737 it was the separate review session that caught errors the building session had missed.

### Orchestration: one Coordinator, one agent per phase, unattended

Recommended (Claude Code, desktop app or CLI): open **one Coordinator session** (Sonnet 5.5, medium) and type:

```
/struct-pdf-to-word:coordinate-standard "<file.pdf>"
```

The Coordinator:
1. Runs `setup.sh`, then asks **every decision once, at the start**: the library folder (and whether to back up and replace files already there), whether to keep the normalizations of part (b), and whether to keep suspected source errors of part (c) verbatim or fix obvious typos. The answers go in `HANDOFF.md` under `## Run decisions`.
2. Runs each phase as one of the plugin's **background agents**, with the model and effort from the table above, and starts the next phase itself as soon as the gate passes. Long standards run phases 2, 3a, 3b in page-range chunks and phase 5 as parallel parts. Nobody has to click anything between phases.
   - Not `start_session`: the desktop app does not let a session start sessions on its own turns, only show cards for the user to click.
3. After each agent, **runs the gate itself** (`qa/gate.py <phase>`) and does not trust the agent's report.
   - Not passing: sends the defects back to that same agent.
   - Failing twice: stops and tells you (with a push notification where available).
4. Runs a **completely fresh** independent review agent (phase 5).
   - Findings in part (a): sends them back to phase 4a to fix, then has the reviewer re-check exactly what was fixed.
   - Parts (b) and (c): applies the decisions from step 1; changes go through phase 4a and a re-check the same way.
5. Runs phase 6 to file the result, then reports where the Word file is and what was done with each (b)/(c) item, so you can reverse any of them.

For a run without stops, use a permission mode that does not ask before every edit or command (auto mode, or accept edits), and keep the Mac awake. Word may ask once for access to a folder it has not saved into before.

The Coordinator **never edits content itself**. Phases run **one after another**, because phases 1–4 all edit `ex/src.txt`; only the read-only review parts of phase 5 run side by side.

You can still run each phase by hand with `/struct-pdf-to-word:convert-standard "<work folder>"`.

### Automatic gate: `qa/gate.py`

```bash
venv/bin/python qa/gate.py <phase> [--pages A-B] [--part K]
```

- `<phase>` is `0`, `1`, `2`, `3a`, `3b`, `4a`, `4b` or `5`. `3` runs 3a and 3b together and `4` runs 4a and 4b together, as before the split.
- `--pages A-B` (phases 2, 3, 3a, 3b) checks only what lies on source pages A to B: the chunk's equation numbers appear in order in the output, its `@EQ` keys are in `eqs.txt`, its tables match, its figure images exist. The last chunk also runs the gate without `--pages`.
- `--part K` (phase 5) checks one reviewer's `REVIEW_REPORT.part<K>.md`.

Each output line reads `CHECK <name>: PASS | FAIL | MANUAL | ACCEPTED`; the last line is `GATE <n>: PASS | FAIL`.
- **MANUAL** does not fail the gate, but must be checked by eye, with the conclusion written in `HANDOFF.md`. Examples: equation images, `@GRID` tables, empty cells, figures, layout.
- Each `REVIEW` line of `textdiff.py` ends with an id such as `[r1a2b3c]`. Gate 4b fails until every id has a conclusion in `HANDOFF.md` (section 4, phase 4b).
- **ACCEPTED** is an exception already checked by eye and declared with its reason under `gate_accept` in `standard.json`.
  - Examples from TCVN 2737: Table 4 repeats its header row on every page; Table F.10 has the exponent 10⁵ read as "105".
- Equations are counted automatically in both the source and the output; no hand counting.

---

## 2. Verbatim rules (every phase)

1. **Add nothing, drop nothing, change nothing**: letters, symbols, marks (`*`, `–`, `;`), upper/lower case, **even where the source looks wrong**.
   - Example: the `*` in "СНиП 2.01.07-85*" is part of the document number and must stay.
2. **Empty cells in a source table stay empty.** Do not fill in "–" or anything else.
3. **The source's spelling stays**, inconsistencies included. Example: TCVN 2737 writes both "lô gia" and "lôgia".
   - The only allowed fix is splitting words glued together by extraction, e.g. "giátrị" into "giá trị".
4. **Suspected errors in the source** (e.g. "L = 3" repeated twice in Table G.1 item 2a of TCVN 2737) only go into part (c) of the report. **Never fix them yourself.**
5. **Obvious errors in the source** may be proposed for correction, but must go into part (b) for the user to approve. **Never change anything silently.**
   - Font errors, e.g. Cyrillic "т" typed for "m", or "∈" typed for "ε".
   - Inconsistent symbols, e.g. W_K in the text but W_k in the equation.
   - Missing punctuation.
   - Anything added: a cover line you created, punctuation you added.
6. **When the PDF's text layer differs from what is visible**, follow **what is visible on the page**, and record it in (b) for the user to approve.
   - Example: the caption of Figure C.1 in TCVN 2737 has "z0" in the text layer, but the page shows "Z0 = Z1".
   - Example: Cyrillic "т" looks exactly like "m".
7. **Where bold/italic runs meet, or where an equation sits inside a sentence**, check the spaces on both sides.
8. **The report** (end of phase 4b and phase 5) always has 3 separate parts:
   - **(a)** content deviations from the source: must be zero, or each one listed with its page;
   - **(b)** deliberate normalizations, waiting for the user's approval;
   - **(c)** suspected errors in the source itself, noted only.

---

## 3. Setup and folders

**Machine requirements:**
- macOS with **Microsoft Word**. Word provides `mathml2omml.xsl` for equation conversion, and is used to update the TOC and export the PDF.
- Python 3.9 or later (`python3`).

**Install the plugin** `struct-pdf-to-word`: see the repository `README.md`.
It provides:
- `/struct-pdf-to-word:coordinate-standard`: runs all phases unattended through the plugin's agents (Claude Code);
- `/struct-pdf-to-word:convert-standard`: phases 0–4 and 6;
- `/struct-pdf-to-word:review-standard`: phase 5.

**Work folder** (one per standard, created by `setup.sh`):

```
<work folder>/
├── src.pdf          ← the source PDF
├── standard.json    ← settings for this standard (section 6)
├── HANDOFF.md       ← status, remaining work, normalizations awaiting approval
├── scripts/, qa/    ← tools (copied from the plugin)
├── venv/            ← Python environment
└── ex/              ← intermediate data (created in phase 1, edited in phases 1–3)
```

The folder names `scripts`, `qa`, `ex`, `img` are used directly by the code; keep them lowercase.

**Standards library** (phase 6): a folder the user chooses (ask once if it is not known). Suggested layout:

```
<library>/<document number>/<year>/
├── 01. ORIGINAL/   <file_stem> (original).pdf
└── 02. FORMATTED/  <file_stem> (formatted).docx + .pdf
```

Follow the user's own layout and naming if their library already has one.

---

## 4. Phases in detail

Run the commands below inside the work folder.

### Phase 0. Prepare — Sonnet 5.5, medium

1. Check the PDF has a text layer: open it with PyMuPDF and count characters on a few pages. If it is a scan, **stop** and tell the user: this workflow does not handle scans yet (see `ROADMAP.md` in the repository).
2. Create the work folder:
   ```bash
   zsh "<plugin>/skills/convert-standard/tools/setup.sh" "<file.pdf>" "<work folder>"
   ```
3. Fill in `standard.json`:
   - document number and title;
   - `skip_pages`: pages that are not body content (back cover, contents, foreword);
   - `first_body_page`: the first page of body content;
   - `page_offset`, `header_y`, `footer_y`: printed page number versus PDF page number, and the header/page-number zones. `gate.py 0` reads the printed page numbers and header positions from the PDF and reports the right values if yours differ;
   - `foreword`: the foreword **copied verbatim** from the PDF.
4. Write into `HANDOFF.md`: the source's page count, numbered equation count, table count and figure count (counted from the PDF). These are the reference numbers for later phases.

### Phase 1. Extraction and structure — Sonnet 5.5, high

```bash
venv/bin/python scripts/extract.py src.pdf ex
```

```bash
venv/bin/python scripts/clean.py ex/draft.md ex/src.txt
```

- `extract.py` produces:
  - `ex/draft.md`: text per page, with bold/italic marks, subscripts, and the positions of equations, figures and tables;
  - `ex/tables.json`: the cells of each table;
  - `ex/rects.json`: coordinates of figures and equations;
  - `ex/img/`: figure images.
- `clean.py` detects headings, joins paragraphs across pages, merges subscripts and tags each line's type.

Then edit `ex/src.txt` with the syntax in section 5 until it matches the PDF:
- headings, lists, notes, terms, the list of symbols;
- **normative references and the bibliography**: check every character of each document number (`*`, `/`, `-`, spaces);
- **the ends of sentences with inline symbols**: compare with the PDF. Sentences with Symbol-font characters (δ, Δ…) often lose their tail, e.g. F.14.1 of TCVN 2737 lost "(xem F.19)".

Gate:

```bash
venv/bin/python scripts/build.py out.docx
```

```bash
venv/bin/python qa/structure.py out.docx
```

The list of clause numbers and Table/Figure captions must match the source exactly (`differences 0`).

`gate.py 1` also runs two checks on `out.docx`, so that defects are fixed here and not carried through every later phase:
- `qa/spacing.py out.docx`: words glued by extraction and the spacing rules (as in phase 4a);
- `qa/charset.py out.docx`: letters from another script inside a word, and invisible or private-use characters. It reports Cyrillic look-alikes (`В25` with a Cyrillic `В`, `°С` with a Cyrillic `С`, a lone Cyrillic `М` or `т`), Greek letters inside a Latin or Vietnamese word in text, and control, format or private-use characters (soft hyphen, zero-width space, Symbol-font code points such as U+F03D), each with the source pages where the same token occurs. Greek letters standing alone, with digits or in math are fine; so are real Cyrillic words such as "СНиП".
  - A look-alike letter is a normalization: record it in part (b), then replace it everywhere (`src.txt`, `tables.json`, `table_fix`) and rerun until nothing is left. On TCVN 5574, 228 Cyrillic "В" stayed in the tables from phase 1 until the review.
  - Anything that is right as it is (notation typed as text, a real Cyrillic abbreviation) goes under `gate_accept` `charset` with its reason, after looking at the page.

`charset.py` also reads text files (`venv/bin/python qa/charset.py ex/src.txt`, or `ex/draft.md` with its page markers), which is quicker for a sweep while editing.

### Phase 2. Equations — Opus 5.5, high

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

Gate:
1. Rebuild:
   ```bash
   venv/bin/python scripts/build.py out.docx && zsh scripts/finalize.sh out.docx out_f.docx out.pdf
   ```
2. Export the equation comparison images:
   ```bash
   venv/bin/python qa/eqsheet.py out.pdf
   ```
   Open **every** image `qa/eq*.png`. Source on the left, output on the right. Compare subscripts, exponents, fractions, roots, signs and equation numbers.
3. Check the Greek letter counts:
   ```bash
   venv/bin/python qa/greek.py out.pdf
   ```
   They must match the source. Look at the context of any difference with `qa/greekctx.py out_f.docx`.
4. The number of equation numbers `(n)` in `out.pdf` equals the count recorded in phase 0.

### Phase 3a. Tables — Opus 5.5, high

- **Tables that `tables.json` reads correctly:** use `@TABLE pPAGEtN`.
  - Fix misread cells with `table_fix` in `standard.json`, as `{"wrong text": "right text"}`.
- **Complex tables** (multi-level merged cells, math in cells, tables `tables.json` misreads badly): retype them as an `@GRID ... @ENDGRID` block (section 5).
- **Tables printed on landscape pages** (many columns): list their captions under `landscape_tables` in `standard.json` (section 6). On a portrait page their cells break one character per line.
- **Empty source cells** stay empty.

Gate (after rebuilding as in phase 2): `venv/bin/python qa/gate.py 3a`, which runs:
1. ```bash
   venv/bin/python qa/tabcmp.py out_f.docx
   ```
   Every table `OK`. `@GRID` tables report `src 0` because the machine cannot read them; compare them cell by cell by eye (`scripts/zoom.py` crops the same region from both PDFs). Each line ends with the table's source pages, which `--pages` uses.
2. Also run:
   ```bash
   venv/bin/python qa/tabwords.py out_f.docx
   ```
   No glued or misread words left in tables.
3. The table count equals the count recorded in phase 0.

### Phase 3b. Figures — Sonnet 5.5, high

- **Figures:** `@FIG key` where the figure goes; `@FIG key scale=0.9` shrinks one that would leave half a page empty.
- A figure the PDF splits into several pieces is declared under `merge_figs` in `standard.json`, then run:
  ```bash
  venv/bin/python scripts/merge_figs.py
  ```
- Text inside a figure is part of the cropped image; legends (`LEGH`/`LEG`) and notes below it stay text.

Gate (after rebuilding as in phase 2): `venv/bin/python qa/gate.py 3b`. Every `@FIG` key has its image in `ex/img/`; the figure count equals the count recorded in phase 0; compare every figure with the source page side by side (`scripts/side2.py`, `scripts/zoom.py`): no piece missing, nothing cropped short. The table numbers are checked again automatically, so a figure edit that breaks a table is caught.

### Phase 4a. Build and automatic checks — Sonnet 5.5, high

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

Run the full set of checks (`venv/bin/python qa/gate.py 4a` runs them all except `tabwords.py`, `eqsheet.py` and `greek.py`):

| Check | Command | Passes when |
|---|---|---|
| Spacing | `venv/bin/python qa/spacing.py out_f.docx` | `glued: 0`, or every line left checked by eye and listed under `gate_accept` `spacing` (for example a symbol times a variable, `R_bt b`). Lines with `[relation]`, `[paren]`, `[symbol]`, `[dash]` come from spacing rules: a relation sign without spaces, a word glued to "(" or ")", a word glued to a symbol or a prime, a dash glued to a word ("−theo"). Fix them in `src.txt` where the source image shows a space; a sweep of `src.txt` for the same pattern usually finds more |
| Characters | `venv/bin/python qa/charset.py out_f.docx` | `suspects: 0`, or every line left checked by eye and listed under `gate_accept` `charset` (as in phase 1) |
| Structure | `venv/bin/python qa/structure.py out_f.docx` | `differences 0` |
| Equations | `qa/eqsheet.py out.pdf`, `qa/greek.py out.pdf` | As in phase 2 |
| Tables | `qa/tabcmp.py out_f.docx`, `qa/tabwords.py out_f.docx` | As in phase 3a |
| Figures | `gate.py 4a` | Every figure image present (phase 3b) |
| Layout | `scripts/side2.py`, `scripts/zoom.py`, `scripts/pages.py` to put source and output pages side by side as images | All table borders present, equation numbers right-aligned, no cropped figure, no stray blank page |

Phase 4a may run `qa/textdiff.py out_f.docx` to fix obvious losses it can see, but the conclusions on `REVIEW` lines belong to phase 4b.

### Phase 4b. `REVIEW` lines — Opus 5.5, high

```bash
venv/bin/python qa/textdiff.py out_f.docx
```

The script filters noise itself; what is left is printed as `REVIEW p<page> … | SRC: … | OUT: … [r1a2b3c]`. For **every** `REVIEW` line, open that region of the source page image (`scripts/zoom.py`) and of `out.pdf`, then write one line under `## Conclusion for each REVIEW line of textdiff.py (phase 4b)` in `HANDOFF.md`, starting with the id:

```
- r1a2b3c p23 noise: text inside Figure 5 (cropped image)
- r4d5e6f p41 real: "(xem F.19)" lost at the end of 8.2.3, fixed in src.txt
```

- Never skip one because it "looks like noise". Real noise is usually text inside figures, or a "Bảng … (kết thúc)" line.
- A real difference is fixed in `ex/src.txt`, verbatim from the page image, then rebuilt and finalized as in phase 4a; its line disappears or gets a new id, so conclude what the new run prints. A difference you cannot fix goes into part (a).
- One real difference usually means a pattern (section 8): sweep `src.txt` for the same pattern.

Gate: `venv/bin/python qa/gate.py 4b` fails until every id printed by `textdiff.py` has a conclusion. `gate.py 4` runs 4a and 4b together.

At the end of phase 4b, write the 3-part report (a)(b)(c) into `HANDOFF.md`, then move to phase 5 **in a new session**.

### Phase 5. Independent review — Opus 5.5, high, new session

Open a new session in the work folder and run `/struct-pdf-to-word:review-standard`.

The review session:
- **does not read** the history of earlier sessions;
- uses only `src.pdf`, `out_f.docx`, `out.pdf` and `HANDOFF.md`;
- reruns every automatic check, then looks by eye at:
  - **every** `REVIEW` line;
  - **every** equation;
  - **every** `@GRID` table;
  - empty cells;
  - document numbers in the normative references;
  - the ends of sentences with inline symbols;
- **never edits the files**. It only writes `REVIEW_REPORT.md` with parts (a)(b)(c), each finding with its page and exact place.

**Long standards** (over about 80 pages): 2 or 3 reviewers run at the same time, each on a page range (`review-standard --pages A-B --part k`). Each writes `REVIEW_REPORT.part<k>.md` with the same headings and passes `qa/gate.py 5 --part k`. Then:

```bash
venv/bin/python qa/review_merge.py
```

merges the parts into `REVIEW_REPORT.md` (rows of (a), (b), (c) renumbered, nothing dropped), and `qa/gate.py 5` checks the merged report. A re-check updates the part file, then the merge runs again.

If part (a) has findings: go back to phase 4a to fix them, then re-review exactly what was fixed.

### Phase 6. Deliver and file

After the user approves parts (b) and (c) (in a Coordinator run: after the `## Run decisions` policy has been applied):
1. Copy `src.pdf` to `01. ORIGINAL/<file_stem> (original).pdf` in the library (section 3).
2. Copy `out_f.docx` and `out.pdf` to `02. FORMATTED/<file_stem> (formatted).docx/.pdf`.
3. Run `zip -d "<file>.docx" '*/'`, because OneDrive/SharePoint may reject a .docx whose zip still has directory entries.
4. Keep the work folder (especially `ex/` and `standard.json`) to fix and rebuild later.

---

## 5. `ex/src.txt` syntax

| Line starts with | Meaning |
|---|---|
| `@TITLE a \| b \| c` | Title lines at the top of the document |
| `# 8 Name`, `## 8.7 Name`, `### 8.7.1 Name` | Level 1/2/3 headings (go into the TOC) |
| `#A Phụ lục A \| (tham khảo) \| Name` | Appendix heading |
| `**8.7.2** Text…` | Unnamed clause (bold number at the start of the paragraph) |
| (plain text) | Paragraph |
| `> …`, `>> …`, `>>> …` | Indented paragraph, level 1/2/3 (symbol explanations, lists) |
| `@C …` / `@R …` | Centered / right-aligned paragraph |
| `@T a\tb\tc` | Line with tabs |
| `CAP Bảng 6 – …` / `CAP Hình F.2 – …` | Table/figure caption. "(tiếp theo)" or "(kết thúc)" joins it onto the previous table |
| `NOTE …` | Small-print note |
| `LEGH CHÚ DẪN:` / `LEG 1 – …` | Figure legend |
| `SYM $F$ Tải trọng` | One line of the list of symbols |
| `TERM 3.1.1` + `TERMNAME **Name** (english), $X$` | Term |
| `@EQ key` | Equation, LaTeX taken from `eqs.txt`. Options after the key: `left` or `left=<cm>` (flush left with that indent, default 1.0 cm, for an unnumbered formula the source does not centre), `pt=<size>` (smaller font for a formula wider than the line; the number keeps the body size), e.g. `@EQ p71_1 left`, `@EQ p111_2 pt=10.5` |
| `@MATH (number) LaTeX` | Display equation typed inline. Options in brackets: `@MATH[left=0.5,pt=10.5] (n) LaTeX` |
| `@FIG key` | Figure cropped from the PDF. `@FIG key scale=0.9` shrinks it, e.g. so that it fits under the text above instead of leaving half a page empty |
| `@NEWPAGE` | The next paragraph, heading or table starts a new page (for example the bibliography, where the source starts a new page) |
| `@TABLE key` | Table taken from `tables.json` |
| `@GRID 1.6,1,1 H=1` … `@ENDGRID` | Hand-typed table |
| `@RULE …`, `@SKIP …` | Ignored |

The Vietnamese keywords (`Bảng`, `Hình`, `Phụ lục`, `CHÚ DẪN`, `tiếp theo`, `kết thúc`) are matched by the scripts as they appear in Vietnamese standards. Keep them exactly as in the source.

Inside a line:
- `**bold**`, `*italic*`;
- `\*` is a literal asterisk, e.g. `СНиП 2.01.07-85\*`;
- `$W_{k}$`, `$h^{2}$`, `$\bar{α}$` are math symbols. Greek letters can be written directly or as `\gamma`.

`@GRID` tables:
- The numbers after `@GRID` are the relative column widths.
- `H=n` is the number of header rows.
- One row per line, cells separated by ` | `.
- A `<` cell merges with the cell to its left; a `^` cell merges with the cell above.
- A cell starting with `L:` is left-aligned.
- An empty cell stays empty: nothing between the two `|`.

```
@GRID 1.6,1,1,1,1,1 H=1
**Dạng địa hình** | $c_{r}$ | $ℓ$, m | $\bar{ε}$ | $\bar{b}$ | $\bar{α}$
A | 0,15 | 198,12 | 1/8 | 0,80 | 1/9
@ENDGRID
```

---

## 6. `standard.json`

| Key | Meaning | Example (TCVN 2737:2023) |
|---|---|---|
| `code` | Document number, used in the header and on the cover | `"TCVN 2737:2023"` |
| `file_stem` | File name when filed | `"TCVN 2737-2023"` |
| `header_title` | Title in the header | `"Tải trọng và tác động"` |
| `cover_title`, `cover_subtitle`, `cover_title_en` | Title lines on the cover | `"TẢI TRỌNG VÀ TÁC ĐỘNG"`, `"TIÊU CHUẨN THIẾT KẾ"`, `"Loads and Actions – Design standard"` |
| `cover_place_year` | Last line of the cover | `"HÀ NỘI – 2023"` |
| `cover_national_standard_en` | Small line under the colour band (`""` if unused) | `"NATIONAL STANDARD"` |
| `foreword` | Foreword paragraphs, **copied verbatim** | |
| `skip_pages` | Pages left out of the draft | `[2, 3, 4, 5]` |
| `first_body_page` | First page of body content, used by the check scripts | `6` |
| `page_offset` | Printed page number = PDF page + `page_offset`. Decides inner/outer margins during extraction | `1` (TCVN 5574:2018: `2`) |
| `header_y`, `footer_y` | Text above `header_y` (header) or below `footer_y` (page number) is ignored; pt coordinates on a portrait page | `50`, `788` (TCVN 5574:2018: `60`, `782`) |
| `glue_split` | Glued words specific to this standard | `{"giátrị": "giá trị"}` |
| `table_fix` | Fixes for misread table cells | |
| `merge_figs` | Figures to merge from several pieces, by caption prefix: `{"Hình D.1": null, "Hình F.5a": "Mặt bằng"}`. The value is `null`, or the text of a label printed above the first piece where the picture must start. Sub-captions between the pieces go into the picture; legends (`LEGH`/`LEG`) and notes below stay text | |
| `landscape_tables` | Tables the source prints on landscape pages, by caption prefix. A list item groups consecutive tables into one landscape section; each table takes its continuation captions, unit line and notes with it. The caption prefix matches whole numbers only ("Bảng 1" does not match "Bảng 10") | `["Bảng 10", ["Bảng 6", "Bảng 7"]]` (TCVN 5574:2018) |
| `landscape_table_pt` | Font size of the landscape tables (`null`: the normal table size) | `9` (TCVN 5574:2018, 24 columns) |
| `gate_accept` | `qa/gate.py` exceptions checked by eye, with reasons: `{"table numbers": {"4": "reason"}, "spacing": {"Rbtb": "reason"}, "charset": {"Δt": "reason"}, "structure": {"1.1 -> 11.1": "reason"}}` (a `spacing` or `charset` key is the token as `spacing.py` / `charset.py` prints it; a `structure` key is "source -> docx" of one `structure.py` difference, for a heading number the user approved correcting) | Tables 4, F.10 |

To change the font, size or margins, edit `FONT`, `BODY`, `TABLE_PT`, `M_L…` (landscape pages: `LM_L…`) at the top of `scripts/build.py`.

---

## 7. Lessons from TCVN 2737:2023

- **Equation numbers** use Word's equation-array syntax with two runs: the `#` run is a normal math run, the `(n)` run has `m:nor`.
  - Setting `m:nor` on the `#` too makes Word print "#(7)".
  - Leaving `(B.1)` in math mode makes Word print "(B. 1)".
- **Table borders** must be set explicitly on **every cell**, including the continuation parts of vertically merged cells (`apply_borders` in `build.py`). Otherwise merged cells lose edges.
- **Hand-editing many lines easily loses content.** Equations (19)–(21) and the β list were lost once. After each large round of edits:
  - recount equations, tables and figures;
  - run `structure.py` and `textdiff.py`.
- **Spaces get lost during extraction**, because the PDF places characters by coordinates:
  - errors like "A1:**Căn", ")đối", "0°,áp", "dấu.Các", "2010(ISO";
  - `build.py` fixes them (`fix_text_spacing`), and `spacing.py` checks again.
- **Errors that slipped through the first delivery and were caught by the separate review session:**
  - "(xem F.19)" lost;
  - the `*` lost in "СНиП/SNiP 2.01.07-85*";
  - an extra space in "2.01.07- 85";
  - "–" added to an empty cell of Table F.1;
  - "z0" turned into "Z0";
  - about 27 lost spaces;
  - unannounced normalizations: "∈̄" to "ε̄", "т" to "m", W_K to W_k, an added ";".

  The line reporting the lost "(xem F.19)" was already in the `textdiff.py` output, but was dismissed as noise. That is why phase 5 must be a separate session and every `REVIEW` line must be checked by hand.
- **Text inside figures** is part of an image cropped from the source and cannot be edited. This is an accepted limitation.

---

## 8. Lessons from TCVN 5574:2018

These apply to any document; the 5574 cases are only the examples.

- **Equations: pick the LaTeX that gives the right OMML.**
  - Write a bar over a symbol as `\bar{M}`, never `\overline{M}`: `\overline` becomes an accent with U+2015, which Word draws as a line *through* the letter. `\bar` gives `m:bar`, a real overbar.
  - Other accents (arc ν̑, tilde γ̃) are typed as the combining character after the letter (U+0311, U+0303); `\hat` or `\overparen` come out as a limit, not an accent.
  - Check brackets made with `\left( … \right)` on the PDF; when the size looks wrong, type the brackets plainly.
- **Measure the page geometry in phase 0**, before extracting: `page_offset` (printed page = PDF page + offset; 2 in 5574, so inner and outer margins swapped), `header_y` and `footer_y` (60 and 782 in 5574). Wrong values leave the running header and page numbers in the text, and each one becomes a `REVIEW` line in every later phase.
- **Layout that the source needs goes into options, not patch scripts.** 5574 needed landscape tables, flush-left unnumbered formulas, a smaller font for one wide formula and a page break before the bibliography; phase 4 first patched `out.docx` with scripts in `ex/`. Use the options instead (`landscape_tables`, `@EQ key left`, `pt=`, `@NEWPAGE`, `@FIG key scale=`, sections 5 and 6), and report anything still missing as a tool defect for the plugin.
- **If a work folder does need a patch script, the rebuild order is part of the document.** Run `scripts/build.py` → every patch in `ex/`, in a fixed order → `scripts/finalize.sh`, from one script (for example `ex/rebuild.sh`), and write that command in `HANDOFF.md`. A later session that rebuilds with the plain command silently loses the patches. A patch may change layout only, never text.
- **One missing space usually means a pattern.** The review of 5574 found 33 lost spaces; a sweep of `src.txt` for the same patterns found 108 more lines: a relation sign glued to a symbol or number (`$μ$= 0,01`), a digit or ")" glued to a word ("14thì", "(1/r)được"), a dash glued to a word ("−theo"), a prime glued to a word ("S′đến"). The source text layer is split around inline formulas, so the comparison with the source misses these; `spacing.py` checks them as rules (`[relation]`, `[paren]`, `[symbol]`, `[dash]`). After every fix of this kind, sweep `src.txt` for the same pattern.
- **A dash that explains a symbol is "–" (U+2013), a minus is "−" (U+2212).** "$e_0$ – theo 8.1.2.2.4" is an explanation dash with spaces; "h − a" is subtraction. Keep what the page shows.
- **Look-alike letters from other scripts.** The 5574 text layer had Cyrillic "В" and "С" for Latin B and C in concrete classes ("В25"). Replacing them is a normalization: part (b), with the user's approval, then replace everywhere (`src.txt`, `tables.json`) and check that no Cyrillic letter is left. `charset.py` now finds them in gate 1, before they spread through every later phase.
- **Source errors stay unless the user decides otherwise.** In 5574 the user approved fixing obvious typos listed in part (c) (for example "ISO 6394-2" for "ISO 6934-2", a heading numbered "1.1" under clause 11). Fix only those, one by one against the page image, and record each as "fixed: old → new".
- **`gate_accept` records the exceptions checked by eye**, each with its reason, the page looked at and, for a user decision, its date (section 6):
  - `table numbers`: a table whose numbers differ from `find_tables` for a known reason, such as a rotated page number caught in the table frame of a landscape page, a header row repeated on a continuation page, or a typo the user approved fixing;
  - `spacing`: a token that is notation, not a lost space, such as `R_bt b` (R_bt times b);
  - `charset`: a token that is right as the page shows it, such as notation typed as text or a real Cyrillic abbreviation;
  - `structure`: a heading number the user approved correcting, as `"1.1 -> 11.1"`.
  Never add an entry to make the gate pass without having looked at the page.
- **Word needs access to the work folder.** The first `finalize.sh` run in a new folder makes Word ask for access ("Grant File Access"). Answer it in Word; `finalize.sh` stops with a message instead of hanging when the dialog is left open.

---

## 9. Feeding lessons back into the plugin

Every conversion trips over something: a layout the tools do not handle, a check that misfires, a step that fails twice. Once the Word file is done, those trips are what makes the plugin better for the next document. Collect them during the run and, at the end, offer the user to send them to the plugin repository (`nhutruong-struct/struct-pdf-to-word`).

**During the run**, keep `HANDOFF.md` → `## Lessons for the plugin` up to date: one line per trip, with the phase, what happened and how it was solved.

**At the end** (after phase 6, or after the final report when there is no phase 6), look through the work folder for:
- the `Lesson:` lines of every phase and the `## Lessons for the plugin` list;
- steps that failed twice or were `BLOCKED`, and how they were unblocked;
- `gate_accept` entries: each one is a check that misfired or a real exception the check could learn;
- patch scripts and files in `ex/` that the plugin did not create (`ex/*.py`, `ex/rebuild.sh`…): each one is a missing option or a tool defect;
- the same manual fix repeated many times (a sweep of `src.txt`, a hand-typed `@GRID` table);
- `REVIEW` lines or review findings that a script could have caught.

Sort each item:

| Kind | Goes to | Example |
|---|---|---|
| Tool defect or missing check | `tools/scripts/`, `tools/qa/` (+ `gate.py`) | `spacing.py` reporting `L_y` as glued words |
| Missing option | `build.py` + `standard.json` / `src.txt` syntax (sections 5, 6) | landscape tables, `@EQ key left` |
| Workflow lesson for any document | this file, a section "Lessons from <document>" | `\bar` instead of `\overline` |
| One-off of this document | nothing | a misprint in one table |

Then ask the user **one question**: open a pull request with the lessons (recommended when there is at least one item of the first three kinds), open an issue only, or not now. Never publish without their yes: the repository is public.

**Copyright.** The source and the converted files are copyrighted. A pull request or issue never contains `src.pdf`, `out*.docx`, `out.pdf`, files from `ex/`, or more than a few words of the document's text. Describe the pattern, give the document number and page, and show it with a synthetic example (`$μ$= 0,01`, a two-row table you typed yourself).

**Pull request** (needs the GitHub CLI `gh`, signed in):
1. Work in a clone outside the work folder: `gh repo clone nhutruong-struct/struct-pdf-to-word` if the user can push to it, else `gh repo fork nhutruong-struct/struct-pdf-to-word --clone`. Branch from `develop` (`fix/…`, `feature/…` or `docs/…`).
2. Follow `CONTRIBUTING.md` and `AGENTS.md`: English, the rules that must not change, version bump in the three manifests and a `CHANGELOG.md` entry.
3. Test a tool change on a **copy** of the work folder (rerun `setup.sh` on the copy to pick up the changed tools, then the gates), never on the finished work folder itself.
4. Run `python3 tools/validate.py` and `claude plugin validate .`, then open the pull request into `develop`, listing each lesson, where it came from (document number, page) and how it was tested.
5. In the Claude desktop app this is a task of its own: start it as a new session the user can follow (on the user's own turn, right after their yes), with the sorted list in the brief.

**Issue only** (or no `gh`): one issue per kind, with the "Conversion problem", "Bug report" or "Feature request" template (`gh issue create`). Without `gh`, write the text to `PLUGIN_FEEDBACK.md` in the work folder and give the user the link https://github.com/nhutruong-struct/struct-pdf-to-word/issues/new/choose.
