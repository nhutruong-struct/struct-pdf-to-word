# Lessons from real conversions

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.

Add a lesson as one short bullet written for any document, under a heading per source document.

## Lessons from TCVN 2737:2023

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

## Lessons from TCVN 5574:2018

These apply to any document; the 5574 cases are only the examples.

- **Equations: pick the LaTeX that gives the right OMML.**
  - Write a bar over a symbol as `\bar{M}`, never `\overline{M}`: `\overline` becomes an accent with U+2015, which Word draws as a line *through* the letter. `\bar` gives `m:bar`, a real overbar.
  - Other accents (arc ν̑, tilde γ̃) are typed as the combining character after the letter (U+0311, U+0303); `\hat` or `\overparen` come out as a limit, not an accent.
  - Check brackets made with `\left( … \right)` on the PDF; when the size looks wrong, type the brackets plainly.
- **Measure the page geometry in phase 0**, before extracting: `page_offset` (printed page = PDF page + offset; 2 in 5574, so inner and outer margins swapped), `header_y` and `footer_y` (60 and 782 in 5574). Wrong values leave the running header and page numbers in the text, and each one becomes a `REVIEW` line in every later phase.
- **Layout that the source needs goes into options, not patch scripts.** 5574 needed landscape tables, flush-left unnumbered formulas, a smaller font for one wide formula and a page break before the bibliography; phase 4 first patched `out.docx` with scripts in `ex/`. Use the options instead (`landscape_tables`, `@EQ key left`, `pt=`, `@NEWPAGE`, `@FIG key scale=`, in `src-syntax.md` and `standard-json.md`), and report anything still missing as a tool defect for the plugin.
- **If a work folder does need a patch script, the rebuild order is part of the document.** Run `scripts/build.py` → every patch in `ex/`, in a fixed order → `scripts/finalize.sh`, from one script (for example `ex/rebuild.sh`), and write that command in `HANDOFF.md`. A later session that rebuilds with the plain command silently loses the patches. A patch may change layout only, never text.
- **One missing space usually means a pattern.** The review of 5574 found 33 lost spaces; a sweep of `src.txt` for the same patterns found 108 more lines: a relation sign glued to a symbol or number (`$μ$= 0,01`), a digit or ")" glued to a word ("14thì", "(1/r)được"), a dash glued to a word ("−theo"), a prime glued to a word ("S′đến"). The source text layer is split around inline formulas, so the comparison with the source misses these; `spacing.py` checks them as rules (`[relation]`, `[paren]`, `[symbol]`, `[dash]`). After every fix of this kind, sweep `src.txt` for the same pattern.
- **A dash that explains a symbol is "–" (U+2013), a minus is "−" (U+2212).** "$e_0$ – theo 8.1.2.2.4" is an explanation dash with spaces; "h − a" is subtraction. Keep what the page shows.
- **Look-alike letters from other scripts.** The 5574 text layer had Cyrillic "В" and "С" for Latin B and C in concrete classes ("В25"). Replacing them is a normalization: part (b), with the user's approval, then replace everywhere (`src.txt`, `tables.json`) and check that no Cyrillic letter is left. `charset.py` now finds them in gate 1, before they spread through every later phase.
- **Source errors stay unless the user decides otherwise.** In 5574 the user approved fixing obvious typos listed in part (c) (for example "ISO 6394-2" for "ISO 6934-2", a heading numbered "1.1" under clause 11). Fix only those, one by one against the page image, and record each as "fixed: old → new".
- **`gate_accept` records the exceptions checked by eye**, each with its reason, the page looked at and, for a user decision, its date (`standard-json.md`):
  - `table numbers`: a table whose numbers differ from `find_tables` for a known reason, such as a rotated page number caught in the table frame of a landscape page, a header row repeated on a continuation page, or a typo the user approved fixing;
  - `spacing`: a token that is notation, not a lost space, such as `R_bt b` (R_bt times b);
  - `charset`: a token that is right as the page shows it, such as notation typed as text or a real Cyrillic abbreviation;
  - `structure`: a heading number the user approved correcting, as `"1.1 -> 11.1"`.
  Never add an entry to make the gate pass without having looked at the page.
- **Word needs access to the work folder.** The first `finalize.sh` run in a new folder makes Word ask for access ("Grant File Access"). Answer it in Word; `finalize.sh` stops with a message instead of hanging when the dialog is left open.

## Lessons from TCVN 10304:2025

These apply to any document; the 10304 cases (124 pages, plugin 2.6.4, unattended Coordinator) are only the examples.

- **Get Word's folder access while the user is still there.** In an unattended run the first `finalize.sh` of phase 2 hung on Word's "Grant File Access" dialog (AppleEvent -1712, then -1728) and the phase was `BLOCKED`. The Coordinator now finalizes an empty document in the work folder at the start, while the user can answer the dialog (`coordinate-standard` section 1).
- **A typo fix after phase 4b means a 4b rerun.** Each line a fix touches gets a new `REVIEW` id, so gate 4b fails again. With the "fix obvious typos" decision, fix typos when phase 4a or 4b meets them; a fix that comes from the review goes with a planned 4b rerun.
- **A superscript lost in extraction moves to the next line.** "kN/m" at the end of a line and a next line starting with "3 …" is "kN/m³"; in 10304 that "3" had even become the number of a note (`NOTE 3 …`). Rejoin it. An `@EQ` line of the draft can also hold plain prose, not an equation: check what the page shows before writing LaTeX.
- **Labels with look-alike letters.** The source typed "(В.1)", "(В.2)", "(В.4)" with a Cyrillic В (p105–106). `gate.py` now reads equation labels through a Cyrillic/Greek → Latin map and lists them (MANUAL): the Latin label in the docx is a normalization for part (b).
- **Table column numbers are not equation numbers.** A header row "(1) (2) … (10)" (Bảng 3, 4, 7, 8, p33–42) reached the right edge of the text, and before the tables were built `gate.py` counted "(9)", "(10)" as equations. A "(n)" with another "(n)" to its left on the same row is now skipped.
- **φ and ϕ swap shapes in Word.** Word's math font draws U+03C6 and U+03D5 the other way round from many source fonts, so every φ in the Word file showed the other shape. WORKFLOW rule 6 follows what is visible: choose the code point that gives the page's shape, check it on the `eqsheet.py` images (`greek.py` prints a `φ+ϕ` row), and record the swap in part (b).
- **`tabcmp.py` OK is not enough.** It compares numbers only: tables E.1 (values out of line with their items), 25 (fraction bars lost) and D.1 (bar over N̄ lost) were `OK`. A continuation page cropped as a figure (p33, p34) is not read at all; it now gets a `WARN` line. Check every table by eye in `out.pdf`.
- **Wrapped lines left unjoined pass every text check.** `textdiff.py` ignores paragraph breaks and type style, so a `NOTE` line followed by its own continuation as a plain line (or the reverse) reached the review: 3 content deviations and 5 layout rows. `qa/wraps.py` (gates 1 and 4a) now finds a line ending without closing punctuation followed by one starting lowercase, with a digit or `$`.
- **A digit before inline math is a product.** "0,1g", "25d" are printed glued; `build.py` used to add a space ("0,1 g"), which phase 4b had to undo. It now keeps what `src.txt` has; write the space only where the page shows one.
- **After a fix round, re-check whole pages.** Reviewers compared only the fixed spots; a neighbouring change on the same page could pass. Compare every page that holds a fix character by character.
- **Front matter options.** The source's TOC listed level-3 clauses (`toc_levels` 3), set its edition line under the code (`cover_subtitle_place` `"code"`), had italics in the foreword (markup now allowed) and an introduction besides the foreword (`# Lời giới thiệu` in `src.txt`). A list of abbreviations needed wider tab stops (`@T[…]`, `t_tab_stops`) and plain symbols (`SYM OCR …`).
