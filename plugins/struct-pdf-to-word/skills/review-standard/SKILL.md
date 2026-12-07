---
name: review-standard
description: Independent final review (phase 5) of a standard converted from PDF to Word with convert-standard. Compares out_f.docx and out.pdf against src.pdf word by word, formula by formula and table by table, and writes REVIEW_REPORT.md with three parts (content deviations, normalizations to approve, suspected errors in the source). Never edits the document. Use in a fresh session, not the one that built the file, when the user asks to review, check or verify a converted standard.
argument-hint: "<work folder> [--child] [--recheck] [--pages A-B --part K]"
---

# Independent review of a standard converted to Word

You are an **independent** reviewer. The Word file was built by another session. Your job is to find every place that differs from the source, not to defend the build.

**Recommended model: Opus 5.5, effort high** (on other agents: the strongest reasoning model). If the session runs another model, suggest switching in one sentence before starting.

Talk to the user in their language.

Workflow and syntax: `../convert-standard/WORKFLOW.md` (relative to this skill's folder). Read section 2 (verbatim rules) and section 4, phases 4a–5.

## Rules

- **Never edit** `out_f.docx`, `out.pdf`, `ex/` or `standard.json`. Only write `REVIEW_REPORT.md`.
- **Do not trust** the conclusions in `HANDOFF.md`. Use it to learn the source counts and the declared normalizations, then check for yourself.
- Every finding names the **source PDF page** and the **exact text**. Nothing vague.
- Never dismiss a `REVIEW` line because it "looks like noise". Conclude it is noise only after looking at the source page image.

## Page range (`--pages A-B --part K`)

A long standard (over about 80 pages) is reviewed by 2 or 3 reviewers at the same time, each on a range of source (PDF) pages. With `--pages A-B --part K`:
- write **`REVIEW_REPORT.part<K>.md`**, never `REVIEW_REPORT.md` (the Coordinator merges the parts with `qa/review_merge.py`). Title line: `# Review report – <document number> – part <K>, pages <A>–<B> – <date>`. Same headings as below, `## (a)`, `## (b)`, `## (c)` included, even when a part is empty;
- run every automatic check on the whole document (they are quick), but report and look at only what lies on pages A to B: `REVIEW` lines whose page is in the range, equations, tables and figures on those pages, and the matching pages of `out.pdf` for the layout;
- part 1 also does step 1 (totals for the whole document) and the front matter (cover, foreword); the other parts skip them;
- check your file with `venv/bin/python qa/gate.py 5 --part K`.

## Steps

Work in the work folder. If `out_f.docx` / `out.pdf` do not exist yet, stop and tell the user to do phase 4 first.

1. **Totals.** Count in the source and the output, and compare with `HANDOFF.md`:
   - numbered equations;
   - tables;
   - figures;
   - body pages.
2. **Structure:**
   ```bash
   venv/bin/python qa/structure.py out_f.docx
   ```
   Must print `differences 0`.
3. **Wording:**
   ```bash
   venv/bin/python qa/textdiff.py out_f.docx
   ```
   For **every** `REVIEW` line, open that region of `src.pdf` (crop an image with PyMuPDF or `scripts/zoom.py`) and of `out.pdf`, then conclude:
   - "real difference": goes into (a);
   - "noise": write the concrete reason.
4. **Spacing and characters:**
   ```bash
   venv/bin/python qa/spacing.py out_f.docx
   ```
   ```bash
   venv/bin/python qa/charset.py out_f.docx
   ```
   Must print `glued: 0` and `suspects: 0`, apart from tokens listed under `gate_accept` in `standard.json` (check those on the page too). Anything left goes into (a); a look-alike letter the build replaced must be listed in (b).
5. **Equations:**
   ```bash
   venv/bin/python qa/eqsheet.py out.pdf
   ```
   Open **every** image `qa/eq*.png` and compare each equation: subscripts, exponents, fractions, roots, signs, equation numbers.
   Then run `qa/greek.py out.pdf`. Look at any difference with `qa/greekctx.py out_f.docx`.
6. **Tables:**
   - Run `qa/tabcmp.py out_f.docx` and `qa/tabwords.py out_f.docx`.
   - For each table reported as `src 0` (hand-typed `@GRID` tables), compare **every cell** by eye with the source table image. Pay special attention to:
     - empty cells;
     - +/− signs and "–";
     - merged cells;
     - subscripts in cells.
7. **Hand-check the usual trouble spots:**
   - normative references and the bibliography: every character of each document number (`*`, `/`, `-`, spaces);
   - the ends of sentences with inline math symbols;
   - notes and figure legends;
   - the foreword against the PDF;
   - the cover: every line not in the source goes into (b).
8. **Layout:** skim every page of `out.pdf` at low resolution (`scripts/pages.py`), looking for:
   - tables missing borders;
   - cropped figures;
   - stray blank pages;
   - equation numbers off their line.

   Layout issues go into their own section, not into (a).

## The `REVIEW_REPORT.md` report

Keep the `## (a)`, `## (b)`, `## (c)` headings exactly: `qa/gate.py 5` looks for them, and counts the numbered table rows under (a).

```
# Review report – <document number> – <date>
Review session: <model>, effort <level>. Files: out_f.docx (<modified time>), out.pdf.

## Summary
<totals; result of each automatic check>

## (a) Content deviations from the source
| # | Source page | Source | Word | Note |

## (b) Deliberate normalizations awaiting the user's approval
| # | Source page | Source | Word | Reason |

## (c) Suspected errors in the source (noted only, not fixed)

## Layout

## Conclusion for each REVIEW line of textdiff.py
```

Run `venv/bin/python qa/gate.py 5` (with `--part K` for a page range) to make sure the report has all 3 parts.

## Child mode (`--child`) and re-check (`--recheck`)

- **`--child`** (started by the Coordinator): do all the steps above. Do not ask the user. End with this report block for the Coordinator:
  ```text
  PHASE REPORT
  Phase: 5 – Independent review [part K, pages A-B] · Status: DONE | BLOCKED
  Gate: qa/gate.py 5 [--part K] → <GATE line, number of (a) rows>
  (a): <count> · (b): <count> · (c): <count> · Layout: <count>
  Report: REVIEW_REPORT.md
  Lesson: <...> | none
  ```
- **`--recheck`**: the Coordinator sends the list of places fixed since the last round.
  - Re-check **exactly those places** in the new `out.pdf`, and rerun the automatic checks.
  - Update `REVIEW_REPORT.md` (or your part file, with `--part K`): mark each (a) row as fixed correctly or not, and add any new error you find.
  - Report again in the same format.

## When run directly (not as a child)

At the end, tell the user briefly:
- the number of items in (a), (b), (c);
- if (a) is not zero: go back to phase 4a to fix (convert-standard), then phase 4b for the `REVIEW` lines that changed, then re-review exactly the fixed places;
- if (a) is zero and the user approves (b) and (c): go on to phase 6 to file the result.
