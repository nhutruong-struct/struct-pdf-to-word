# struct-pdf-to-word

[![CI](https://github.com/nhutruong-struct/struct-pdf-to-word/actions/workflows/ci.yml/badge.svg)](https://github.com/nhutruong-struct/struct-pdf-to-word/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An agent plugin for **Claude Code** (and, experimentally, **Codex**) that turns a technical standard from PDF into a clean, standard Word document **without changing a single word of its content**, and proves it.

- Equations become real Word equations (OMML), not pictures.
- Tables become real Word tables with all their borders; empty cells stay empty.
- Figures are cropped from the source at high resolution.
- The document gets a cover, header/footer and an automatic table of contents.
- A PDF is exported from the finished Word file.

Wording, equations, tables, symbols and numbers are kept **verbatim**. Every phase ends with automatic comparison checks, and the result goes through an **independent review** by an agent that did not build the file. Anything that differs from the source is listed for a person to approve. Nothing is changed silently.

## Contents

- [Why](#why)
- [Status and limits](#status-and-limits)
- [Requirements](#requirements)
- [Install](#install)
- [Quick start](#quick-start)
- [Phases](#phases)
- [What you get](#what-you-get)
- [Tokens and cost](#tokens-and-cost)
- [Feeding lessons back](#feeding-lessons-back)
- [Troubleshooting](#troubleshooting)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## Why

A wrong number in a design standard is dangerous. Generic PDF-to-Word converters lose subscripts, merge table cells, turn equations into images and quietly "fix" text. Retyping by hand is slow and brings its own errors.

This plugin treats the conversion as two equally heavy halves: **building** the document and **proving** it matches the source. The work is split into phases, each with an automatic gate (`qa/gate.py`) that must pass before the next phase starts. The proof ends with a review by a separate agent that compares the result with the source word by word, formula by formula and table by table.

## Status and limits

Current release: **2.6.1** (see the [changelog](CHANGELOG.md)).

| | Supported now | Not yet (see the [roadmap](ROADMAP.md)) |
|---|---|---|
| Documents | Technical standards (TCVN, TCXDVN, QCVN…) in Vietnamese | Other document types and languages |
| Source PDF | A PDF with a **text layer** (exported from Word) | Scans (OCR), two-column layouts |
| Platform | **macOS with Microsoft Word** | Windows, machines without Word |
| Agent | **Claude Code** (desktop app or CLI), with the unattended Coordinator | Codex: phases by hand only |

The workflow was distilled from two real conversions, TCVN 2737:2023 and TCVN 5574:2018. Releases 2.3 to 2.6 (unattended Coordinator, split phases, token savings) came out of the TCVN 5574 run; **a full unattended run on 2.3 or later has not been measured yet**.

## Requirements

- **macOS** with **Microsoft Word**. Word provides the MathML-to-OMML transform for equations, updates the table of contents and exports the PDF.
- **Python 3.9+** as `python3`. Each work folder gets its own `venv/`; `setup.sh` installs the pinned libraries (PyMuPDF, python-docx, lxml, latex2mathml) into it.
- **Claude Code** (desktop app or CLI) with access to Opus and Sonnet, or **Codex**.
- A PDF with a text layer. `setup.sh` reports the median number of characters per page and warns when the PDF looks like a scan.
- Optional: the GitHub CLI `gh`, signed in, to send lessons back to this repository after a run.

## Install

### Claude Code

One step, in a terminal:

```bash
claude plugin install struct-pdf-to-word --marketplace nhutruong-struct/struct-pdf-to-word
```

or inside a Claude Code session:

```text
/plugin install struct-pdf-to-word --marketplace nhutruong-struct/struct-pdf-to-word
```

This adds the marketplace from the repository's default branch, `develop`, where reviewed work lands before a release. To follow **releases only**, add the marketplace at `master` and install from it:

```bash
claude plugin marketplace add nhutruong-struct/struct-pdf-to-word@master
```

```bash
claude plugin install struct-pdf-to-word@struct-pdf-to-word
```

Update later with:

```bash
claude plugin marketplace update struct-pdf-to-word
```

```bash
claude plugin update struct-pdf-to-word@struct-pdf-to-word
```

Start a new Claude Code session after installing or updating. You then have:

| Command | What it does |
|---|---|
| `/struct-pdf-to-word:coordinate-standard <file.pdf \| work folder> [start phase]` | **Recommended.** Asks your decisions once, runs every phase unattended as a background agent with the right model and effort, checks every gate itself and tells you when the Word file is ready. |
| `/struct-pdf-to-word:convert-standard <file.pdf \| work folder> [--phase N] [--pages A-B]` | Runs phases 0–4 and 6 by hand, one phase (or one page range of it) per session. |
| `/struct-pdf-to-word:review-standard <work folder> [--pages A-B --part K]` | Phase 5: the independent review, in a fresh session. |

The plugin also ships three agents that the Coordinator starts: `standard-phase-sonnet` (phases 0, 1, 3b, 4a, 6), `standard-phase-opus` (phases 2, 3a, 4b) and `standard-reviewer` (phase 5, read-only).

### Codex (experimental)

The repository also carries a Codex marketplace (`.agents/plugins/marketplace.json`) and a portable `plugin.json`.

```bash
codex plugin marketplace add nhutruong-struct/struct-pdf-to-word@master
```

Then install `struct-pdf-to-word` from the plugin list (`/plugins` in the Codex CLI, or the Plugins directory in the app) and ask Codex to use the `convert-standard` skill on your PDF. On Codex you run the phases by hand: `convert-standard` for phases 0–4 and 6, and `review-standard` in a new session for phase 5. The Coordinator and the three agents need Claude Code. Use your strongest reasoning model at high effort for phases 2, 3a, 4b and 5. If something does not work on Codex, please [open an issue](https://github.com/nhutruong-struct/struct-pdf-to-word/issues/new/choose).

### From a local clone (contributors)

See [CONTRIBUTING.md → Development setup](CONTRIBUTING.md#development-setup).

## Quick start

1. Open a Claude Code session on **Sonnet, effort medium**. The Coordinator only orchestrates; each agent gets its own model.
2. Choose a permission mode that does not ask before every edit or command (**auto mode** or **accept edits**). Every prompt pauses the run until someone answers it.
3. Type:

   ```text
   /struct-pdf-to-word:coordinate-standard "~/Desktop/TCVN xxxx-yyyy.pdf"
   ```

What happens next:

1. **Setup.** The Coordinator creates the work folder `<file name> - work` next to the PDF and runs `setup.sh`.
2. **One round of questions**, and only one:
   - where to file the result (a library folder, or "keep it in the work folder"), and whether to back up and replace files already there;
   - what to do with **normalizations** the review lists in part (b): keep them (recommended) or follow the source verbatim;
   - what to do with **suspected source errors** in part (c): keep the source verbatim and list them (recommended), or fix obvious typos (never a number, symbol or formula);
   - the start phase, only for a work folder that already has progress.

   The answers go into `HANDOFF.md` → `## Run decisions`.
3. **Unattended run.** Each phase runs as a background agent with the model and effort in the [phases table](#phases). After each agent the Coordinator runs the gate itself (an agent's report is not evidence), sends defects back to the same agent, and starts the next phase as soon as the gate passes. It keeps the Mac awake and sends push notifications where the tools exist.
4. **Long standards** (over about 80 pages) are split by source page range: phases 2, 3a, 3b and 4b run as consecutive agents of about 60 pages each (`qa/gate.py <phase> --pages A-B` per chunk, the full gate after the last one), and the review runs as 2–3 reviewers in parallel whose parts `qa/review_merge.py` merges.
5. **Review and fixes.** Findings in part (a) go back to phase 4a, then 4b, then the reviewer re-checks exactly those places; at most two rounds. Parts (b) and (c) follow your start decisions.
6. **Delivery.** Phase 6 files the Word file and PDF. The Coordinator then reports where they are, every (b)/(c) item and what was done with it, and the turns and tokens of each agent.

The run **stops early only** when a phase fails its gate twice, an agent reports `BLOCKED`, part (a) is still not clean after two fix rounds, or a step needs a decision the start questions did not cover. It then tells you what failed and asks one question.

**Running the phases by hand** (Codex, or to follow every step): open one new session per phase. Each session reads and updates `HANDOFF.md` in the work folder, so it never needs the previous session's history.

| Phase | Session | Command |
|---|---|---|
| 0 | Sonnet, medium | `/struct-pdf-to-word:convert-standard "<file.pdf>"` |
| 1 | Sonnet, high | `/struct-pdf-to-word:convert-standard "<work folder>"` |
| 2, 3a | Opus, high | `/struct-pdf-to-word:convert-standard "<work folder>" --phase 2` (then `--phase 3a`) |
| 3b, 4a | Sonnet, high | `/struct-pdf-to-word:convert-standard "<work folder>" --phase 3b` (then `--phase 4a`) |
| 4b | Opus, high | `/struct-pdf-to-word:convert-standard "<work folder>" --phase 4b` |
| 5 | Opus, high, **new session** | `/struct-pdf-to-word:review-standard "<work folder>"` |
| 6 | Sonnet, low | `/struct-pdf-to-word:convert-standard "<work folder>" --phase 6` (after you approve the review) |

Without `--phase`, `convert-standard` continues from the first unfinished phase recorded in `HANDOFF.md`. A standard under 40 pages may combine phases 0+1 and 2+3a+3b in one session each.

## Phases

| Phase | Work | Agent | Model | Effort | Gate (`qa/gate.py <phase>`) |
|---|---|---|---|---|---|
| 0 | Prepare the work folder, fill in `standard.json`, count equations, tables and figures in the source | `standard-phase-sonnet` | Sonnet | medium | text layer present, Word present |
| 1 | Extract, clean and structure `ex/src.txt` | `standard-phase-sonnet` | Sonnet | high | clause numbers and captions identical to the source; no glued words, no look-alike letters from other scripts (`spacing.py`, `charset.py`) |
| 2 | Retype every equation in LaTeX, check inline symbols | `standard-phase-opus` | **Opus** | high | equation count matches; every equation compared with the source image (`eqsheet.py`); Greek letters match (`greek.py`) |
| 3a | Tables | `standard-phase-opus` | **Opus** | high | every table matches cell by cell (`tabcmp.py`); empty cells stay empty |
| 3b | Figures | `standard-phase-sonnet` | Sonnet | high | every figure image present and compared with the source page |
| 4a | Build the .docx, export the PDF, run every automatic check, fix, layout | `standard-phase-sonnet` | Sonnet | high | every automatic check passes; layout checked side by side |
| 4b | Conclude every `REVIEW` line of `textdiff.py` against the source page image | `standard-phase-opus` | **Opus** | high | every `REVIEW` id has a row in `qa/review_conclusions.tsv` |
| 5 | **Independent review** | `standard-reviewer` | **Opus** | high | part (a) empty; (b) and (c) handled by your decisions |
| 6 | Deliver and file | `standard-phase-sonnet` | Sonnet | low | files in the library |

Gate output is stable and read by the Coordinator: one `CHECK <name>: PASS | FAIL | MANUAL | ACCEPTED` line per check and a last line `GATE <n>: PASS | FAIL`. `MANUAL` lines do not fail the gate but must be checked by eye; `ACCEPTED` is an exception declared with its reason under `gate_accept` in `standard.json`.

Phases 2, 3a, 4b and 5 never run on a smaller model or a lower effort: one wrong subscript or sign costs far more than the extra reasoning. Do not use Haiku for this workflow.

## What you get

**The work folder** (`<file name> - work/`, next to the PDF), kept so the document can be fixed and rebuilt later:

```
<file name> - work/
├── src.pdf                   the source PDF (copied)
├── standard.json             settings for this standard: code, titles, cover, layout options, gate_accept
├── HANDOFF.md                status, source counts, parts (a)(b)(c), run decisions, lessons, usage
├── out_f.docx, out.pdf       the finished Word file and the PDF exported from it
├── REVIEW_REPORT.md          the independent review
├── ex/                       extracted data: src.txt, eqs.txt, tables.json, img/, rects.json
├── qa/                       check scripts, the gate, review_conclusions.tsv, out/ (full check output), sheets
├── scripts/                  build and helper scripts (copied from the plugin by setup.sh)
└── venv/                     Python environment
```

**`REVIEW_REPORT.md`** always has three parts:

- **(a) Content deviations** from the source, each with its page and exact place. Must be empty before delivery.
- **(b) Normalizations** made on purpose (a split glued word, a look-alike letter replaced, what the page shows where the text layer differs). Kept or undone according to your start decision, and listed so you can reverse any of them.
- **(c) Suspected errors in the source itself.** Noted only; kept verbatim unless you chose to fix obvious typos.

**Library filing** (phase 6), into the folder you chose, following your own layout if the library already has one. The suggested layout:

```
<library>/<document number>/<year>/
├── 01. ORIGINAL/    <file_stem> (original).pdf
└── 02. FORMATTED/   <file_stem> (formatted).docx and .pdf
```

Existing files are backed up as `<name>.bak-<YYYYMMDD>.<ext>` before they are replaced, if you chose that; otherwise the run stops before phase 6 and names them.

## Tokens and cost

A conversion is long agent work. The first real conversion with this workflow (TCVN 5574:2018, before 2.6.0) used about **250 million input tokens**, 98 % of them cache reads, and 0.9 million output tokens. Release 2.6.0 cuts the main sources of that cost without loosening a check:

- **Tool allowlists.** The agents load only `Bash, Read, Edit, Write, Glob, Grep` (the reviewer without `Edit`), not every MCP, browser and artifact tool schema.
- **Small reads.** An agent reads `WORKFLOW.md` (the shared rules) and its own phase file, not the whole workflow.
- **Check output to files.** Check scripts write their full output to `qa/out/<check>.txt` and print only counts and the first problem lines.
- **Crops, not pages.** Equations, `REVIEW` lines and review findings are compared on composite sheets of source and output crops (`qa/eqsheet.py`, `qa/reviewsheet.py`).
- **Sweeps.** A repeated fix goes through `scripts/sweep.py` (dry run, then `--apply --select`), not one hand edit after another.
- **Hand-over.** A long agent stops after about 150 turns, writes `## Continue here` in `HANDOFF.md`, and a fresh agent continues.
- **A lean Coordinator** on Sonnet, medium. Work outside the conversion (a plugin fix, a release) goes to a new session, never into the Coordinator.

Measure a run at any time from the work folder:

```bash
venv/bin/python qa/usage.py --since 2026-12-07 --tools
```

It reads the Claude Code transcripts of the work folder and prints one row per session and per agent: model, turns, context at the start and at the peak, input (with cache reads), output, images and minutes. `--tools` adds tool output per tool, and `--handoff` writes the table into `HANDOFF.md` → `## Usage`. The Coordinator puts this table in its final report.

## Feeding lessons back

Every conversion trips over something: a layout the tools do not handle, a check that misfires, a step that fails twice. During a run the Coordinator collects these in `HANDOFF.md` → `## Lessons for the plugin` (the agents' `Lesson:` lines, failed gates, `gate_accept` entries, patch scripts in `ex/`). After the Word file is ready it sorts them (tool defect, missing option, workflow lesson, one-off) and asks **once** whether to open a pull request to this repository, open an issue only, or do nothing. Nothing is published without your yes.

The pull request runs in a separate session, in a clone or fork, following [CONTRIBUTING.md](CONTRIBUTING.md). It never contains the source PDF, converted files, files from `ex/`, or more than a few words of the document's text: only the pattern, the document number and page, and a synthetic example. The full procedure is in [`reference/feedback.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/feedback.md).

## Troubleshooting

**Word asks for "Grant File Access", or `finalize.sh` stops with exit code 2.** The first time Word saves into a folder it asks for access and waits. `finalize.sh` does not hang: after `FINALIZE_TIMEOUT` seconds (default 300) it stops with exit code 2 and names the folder to allow. Switch to Word, allow the folder (or close whatever other dialog is open: file in use, recovered documents, sign-in), close the half-finished copy without saving, and run the phase again. `FINALIZE_TIMEOUT=600` gives Word more time on a very long document; `WORD_DIR=<folder>` makes Word work in a folder it can already write to. The Coordinator warns about this before the first agent; the library folder may need the same permission in phase 6.

**The run keeps pausing.** The session's permission mode asks before edits or shell commands. Switch to auto mode or accept edits before starting the Coordinator; it never changes the mode itself. Keep the Mac awake for a run of several hours (the Coordinator does it in the desktop app).

**The run stopped with a failed gate.** The Coordinator stops when the same phase fails its gate twice. Read the gate output it quotes and the full output in `qa/out/gate-<phase>.txt`, then start again with `/struct-pdf-to-word:coordinate-standard "<work folder>"`; it continues from the first unfinished phase in `HANDOFF.md`. A check that misfires on a real exception can be accepted under `gate_accept` in `standard.json`, with its reason.

**`setup.sh` warns that the PDF has almost no text layer.** The PDF is probably a scan. Scanned PDFs are not supported yet (see the [roadmap](ROADMAP.md)).

**`setup.sh` says "Microsoft Word not found".** Install Word in `/Applications`; without it equations cannot be converted and the PDF cannot be exported.

**A work folder from an older release.** Rerun `setup.sh "<file.pdf>" "<work folder>"` (in the plugin's `skills/convert-standard/tools/`) to refresh `scripts/` and `qa/*.py`. It never touches `ex/`, `standard.json`, `HANDOFF.md` or the data in `qa/`.

Still stuck? Use the [Conversion problem or Bug report template](https://github.com/nhutruong-struct/struct-pdf-to-word/issues/new/choose). Give the document number, the page and a small screenshot; never attach the PDF or the converted file.

## Documentation

| Document | Content |
|---|---|
| [`WORKFLOW.md`](plugins/struct-pdf-to-word/skills/convert-standard/WORKFLOW.md) | The rules every phase shares: phases and gates, verbatim rules, context budget, index |
| [`phases/`](plugins/struct-pdf-to-word/skills/convert-standard/phases/) | One file per phase (`phase-0.md` … `phase-6.md`): what to do and its gate |
| [`reference/running.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/running.md) | Machine setup, work folder and library layout, how the Coordinator runs |
| [`reference/src-syntax.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/src-syntax.md) | `ex/src.txt` syntax: headings, `@EQ`, `@TABLE`, `@GRID`, `@FIG`… |
| [`reference/standard-json.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/standard-json.md) | `standard.json` keys and `gate_accept` |
| [`reference/lessons.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/lessons.md) | Lessons from TCVN 2737:2023 and TCVN 5574:2018 |
| [`reference/feedback.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/feedback.md) | Feeding lessons back into the plugin |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each release |
| [`ROADMAP.md`](ROADMAP.md) | What is done and what comes next |

## Contributing

Bug reports, conversion problems, new checks, new document types, OCR and Windows work are all welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and pick an item from the [roadmap](ROADMAP.md).

Please **never upload copyrighted standards** (source PDFs, converted files, work folders or large extracts) to issues or pull requests. Describe the problem with the document number, the page and a small screenshot of the affected area.

## License

[MIT](LICENSE). The license covers the plugin, not the documents you convert with it.
