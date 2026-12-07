# Roadmap

The goal stays the same at every step: **a PDF in, a clean, standard Word document out, with the content unchanged and proven unchanged.** The order below is a proposal; discuss changes in an issue.

## Now (2.x): make the standard pipeline solid and testable

- Remove what is still specific to TCVN 2737:2023 from the tools:
  - the built-in glued-word list `GLUE_SPLIT` in `scripts/build.py` (move to per-standard `glue_split` or a shared dictionary);
  - the fixed document title in `scripts/conv.py`.
- Synthetic test PDFs (made from Word or LaTeX, no copyrighted text) and unit tests for `extract.py`, `clean.py`, `build.py` and the `qa/` checks, run in CI.
- More `standard.json` profiles for common layouts (TCVN, QCVN, TCXDVN).
- A plugin icon.

## Next (3.x): scanned PDFs and OCR

- Phase 0 detects a scan (no or poor text layer) and routes to a scan pipeline.
- OCR of body text with Vietnamese support (for example OCRmyPDF/Tesseract `vie`, or a vision model), with per-word confidence.
- Equations from images to LaTeX (vision model), compared against the page image the same way as phase 2.
- Tables from images to `@GRID`, compared cell by cell.
- Low-confidence words and cells flagged as `REVIEW` lines, so the independent review still checks everything that is not certain.
- The same build, gates and review as the text-layer pipeline.

## Later: beyond standards

- Other document types: codes and regulations, design guides, textbooks, reports, specifications.
- Profiles for page layout, cover and header styles, chosen per document type.
- Languages other than Vietnamese.

## Platforms

- Windows with Microsoft Word (PowerShell/COM in place of AppleScript in `finalize.sh`, and the Windows path of `mathml2omml.xsl`).
- A path without Microsoft Word (for example LibreOffice for TOC and PDF export, and a bundled MathML-to-OMML transform).
- Better Codex support, including an orchestrated mode without Claude Code child sessions.
