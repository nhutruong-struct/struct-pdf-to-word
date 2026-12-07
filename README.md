# struct-pdf-to-word

[![CI](https://github.com/nhutruong-struct/struct-pdf-to-word/actions/workflows/ci.yml/badge.svg)](https://github.com/nhutruong-struct/struct-pdf-to-word/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An agent plugin for **Claude Code** and **Codex** that turns a PDF into a clean, standard Word document, **without changing a single word of the content**.

- Equations become real Word equations (OMML), not pictures.
- Tables become real Word tables with all their borders.
- Figures are cropped from the source at high resolution.
- The document gets a cover, header/footer and an automatic table of contents.
- A PDF is exported from the finished Word file.

Wording, equations, tables, symbols and numbers are kept **verbatim**. Every conversion is checked by a set of comparison scripts and then by an **independent review session** that did not build the file. Anything that differs from the source is listed for a human to approve. Nothing is changed silently.

> **Status.** Version 2 handles **technical standards (TCVN, TCXDVN, QCVN…) from PDFs that have a text layer**, on **macOS with Microsoft Word**. Scanned PDFs (OCR), other document types and Windows are on the [roadmap](ROADMAP.md). Help is welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Why

A wrong number in a design standard is dangerous. Generic PDF-to-Word converters lose subscripts, merge table cells, turn equations into images and quietly "fix" text. This workflow treats the conversion as two equally important halves, **building** the document and **proving** it matches the source, and splits the work into phases with automatic gates between them.

## Requirements

- macOS with **Microsoft Word** (used to convert equations, update the TOC and export the PDF).
- **Python 3.9+** (`python3`). Each work folder gets its own `venv/`; the libraries are installed automatically.
- **Claude Code** (desktop app or CLI) or **Codex**.
- A PDF with a text layer (exported from Word, not a scan).

## Install

### Claude Code

```bash
claude plugin marketplace add nhutruong-struct/struct-pdf-to-word@master
```

```bash
claude plugin install struct-pdf-to-word@struct-pdf-to-word
```

`@master` installs the latest release. Leave it out to follow `develop`, the default branch where new work lands before release.

Start a new Claude Code session. You now have:

| Command | What it does |
|---|---|
| `/struct-pdf-to-word:coordinate-standard <file.pdf>` | **Recommended.** Asks your decisions once, then runs all 7 phases unattended, one agent per phase with the right model, checks every gate itself, and tells you when the Word file is ready. |
| `/struct-pdf-to-word:convert-standard <file.pdf \| work folder> [--phase N]` | Run phases 0–4 and 6 by hand. |
| `/struct-pdf-to-word:review-standard <work folder>` | Phase 5: independent review, in a fresh session. |

The plugin also ships three agents (`standard-phase-sonnet`, `standard-phase-opus`, `standard-reviewer`) that the Coordinator uses as children in the CLI.

Update later with:

```bash
claude plugin marketplace update struct-pdf-to-word
```

```bash
claude plugin update struct-pdf-to-word@struct-pdf-to-word
```

### Codex (experimental)

The repository also carries a Codex marketplace (`.agents/plugins/marketplace.json`) and a portable `plugin.json`.

```bash
codex plugin marketplace add nhutruong-struct/struct-pdf-to-word@master
```

Then install `struct-pdf-to-word` from the plugin list (`/plugins` in the Codex CLI, or the Plugins directory in the app), and ask Codex to use the `convert-standard` skill on your PDF. Codex runs the phases by hand (`convert-standard`, then `review-standard` in a new session); the `coordinate-standard` Coordinator and the three agents need Claude Code's agents. If something does not work on Codex, please [open an issue](https://github.com/nhutruong-struct/struct-pdf-to-word/issues).

### From a local clone (for contributors)

```bash
git clone https://github.com/nhutruong-struct/struct-pdf-to-word.git
```

The clone checks out `develop`. Load the plugin from it:

```bash
claude --plugin-dir struct-pdf-to-word/plugins/struct-pdf-to-word
```

## Quick start

Open a Claude Code session (Sonnet, effort medium is enough for the Coordinator) and type:

```
/struct-pdf-to-word:coordinate-standard "~/Desktop/TCVN xxxx-yyyy.pdf"
```

The Coordinator creates a work folder next to the PDF and asks its questions once: where to file the result, and what to do with normalizations and suspected source errors. Then it runs every phase as a background agent, checks each gate, runs the independent review and files the Word file and PDF, without waiting for you between phases. It stops early only if a phase fails its gate twice.

For a run without pauses, use a permission mode that does not ask before every edit (auto mode or accept edits) and keep the Mac awake.

To run the phases by hand instead, one new session per phase:

| Phase | Session | Command |
|---|---|---|
| 0–1 | Sonnet, high | `/struct-pdf-to-word:convert-standard "<file.pdf>"` |
| 2, 3a | Opus, high | `/struct-pdf-to-word:convert-standard "<work folder>"` |
| 3b | Sonnet, high | `/struct-pdf-to-word:convert-standard "<work folder>"` |
| 4a | Sonnet, high | `/struct-pdf-to-word:convert-standard "<work folder>"` |
| 4b | Opus, high | `/struct-pdf-to-word:convert-standard "<work folder>"` |
| 5 | Opus, high | `/struct-pdf-to-word:review-standard "<work folder>"` |
| 6 | Sonnet, low | `/struct-pdf-to-word:convert-standard "<work folder>"` (after approving the review) |

A standard over about 80 pages runs phases 2, 3a, 3b and 4b in sessions of about 60 pages each (`--phase 2 --pages 7-66`), and the review in 2–3 parallel parts; the Coordinator does this by itself.

Each session reads and updates `HANDOFF.md` in the work folder, so it does not need the previous session's history.

The workflow is built to keep token use down without loosening a check: agents look at crops and comparison sheets instead of whole pages, check scripts write their full output to `qa/out/` and print only counts and the first problems, repeated fixes go through `scripts/sweep.py`, and a long phase hands over to a fresh agent after about 150 turns. `qa/usage.py` shows the turns and tokens of every session and agent of a run.

## How it works

| Phase | Work | Gate |
|---|---|---|
| 0 | Prepare the work folder, fill in `standard.json`, count equations/tables/figures in the source | text layer present, Word present |
| 1 | Extract text, tables, figures; clean and structure `ex/src.txt` | clause numbers and captions identical to the source; no glued words, no look-alike letters from other scripts |
| 2 | Retype every equation in LaTeX, check inline symbols | every equation compared with the source image |
| 3a | Tables | every table matches cell by cell, empty cells stay empty |
| 3b | Figures | every figure present and compared with the source |
| 4a | Build the .docx, export the PDF, run all automatic checks, layout | every automatic check passes |
| 4b | Judge every line the text comparison flags, against the page image | every flagged line has a conclusion |
| 5 | Independent review in a fresh session | no content deviation left |
| 6 | Deliver and file | user approval |

Each phase has an automatic gate (`qa/gate.py <phase>`, with `--pages A-B` for one chunk of a long standard). The workflow and the verbatim rules are in [`WORKFLOW.md`](plugins/struct-pdf-to-word/skills/convert-standard/WORKFLOW.md); each phase has its own file in `phases/`, and the `src.txt` syntax, `standard.json` keys and lessons learned are in `reference/`.

## Repository layout

```
.claude-plugin/marketplace.json     Claude Code marketplace
.agents/plugins/marketplace.json    Codex marketplace
plugins/struct-pdf-to-word/         the plugin itself (what users install)
├── .claude-plugin/plugin.json      Claude Code manifest
├── plugin.json                     portable manifest (Codex and others)
├── skills/
│   ├── convert-standard/           phases 0–4 and 6: WORKFLOW.md, phases/, reference/, tools/
│   ├── coordinate-standard/        the Coordinator
│   └── review-standard/            phase 5
└── agents/                         child agents for the Coordinator (Claude Code)
tools/validate.py                   repository checks run by CI
```

## Contributing

Bug reports, conversion problems, new checks, new document types and OCR work are all welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [roadmap](ROADMAP.md).

Please **do not upload copyrighted standards** (source PDFs or converted files) to issues or pull requests. Describe the problem with the document number, the page, and a small screenshot of the affected area.

## License

[MIT](LICENSE)
