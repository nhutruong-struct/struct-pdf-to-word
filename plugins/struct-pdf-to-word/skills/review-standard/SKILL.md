---
name: review-standard
description: Independent final review (phase 5) of a standard converted from PDF to Word with convert-standard. Compares out_f.docx and out.pdf against src.pdf word by word, formula by formula and table by table, and writes REVIEW_REPORT.md with three parts (content deviations, normalizations to approve, suspected errors in the source). Never edits the document. Use in a fresh session, not the one that built the file, when the user asks to review, check or verify a converted standard.
argument-hint: "<work folder> [--child] [--recheck]"
---

# Independent review of a standard converted to Word

You are an **independent** reviewer. The Word file was built by another session. Your job is to find every place that differs from the source, not to defend the build.

**Recommended model: Opus 5.5, effort high** (on other agents: the strongest reasoning model). If the session runs another model, suggest switching in one sentence before starting.

Talk to the user in their language.

Workflow and syntax: `../convert-standard/WORKFLOW.md` (relative to this skill's folder). Read section 2 (verbatim rules) and section 4, phases 4–5.

## Rules

- **Never edit** `out_f.docx`, `out.pdf`, `ex/` or `standard.json`. Only write `REVIEW_REPORT.md`.
- **Do not trust** the conclusions in `HANDOFF.md`. Use it to learn the source counts and the declared normalizations, then check for yourself.
- Every finding names the **source PDF page** and the **exact text**. Nothing vague.
- Never dismiss a `REVIEW` line because it "looks like noise". Conclude it is noise only after looking at the source page image.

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
4. **Spacing:**
   ```bash
   venv/bin/python qa/spacing.py out_f.docx
   ```
   Must print `glued: 0`. Anything left goes into (a).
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

Run `venv/bin/python qa/gate.py 5` to make sure the report has all 3 parts.

## Child mode (`--child`) and re-check (`--recheck`)

- **`--child`** (started by the Coordinator): do all the steps above. Do not ask the user. End with this report block for the Coordinator:
  ```text
  PHASE REPORT
  Phase: 5 – Independent review · Status: DONE | BLOCKED
  Gate: qa/gate.py 5 → <GATE line, number of (a) rows>
  (a): <count> · (b): <count> · (c): <count> · Layout: <count>
  Report: REVIEW_REPORT.md
  Lesson: <...> | none
  ```
- **`--recheck`**: the Coordinator sends the list of places fixed since the last round.
  - Re-check **exactly those places** in the new `out.pdf`, and rerun the automatic checks.
  - Update `REVIEW_REPORT.md`: mark each (a) row as fixed correctly or not, and add any new error you find.
  - Report again in the same format.

## When run directly (not as a child)

At the end, tell the user briefly:
- the number of items in (a), (b), (c);
- if (a) is not zero: go back to phase 4 to fix (convert-standard), then re-review exactly the fixed places;
- if (a) is zero and the user approves (b) and (c): go on to phase 6 to file the result.
