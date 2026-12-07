# Running the workflow: setup, folders, orchestration

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.

## Setup and folders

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
├── standard.json    ← settings for this standard (`reference/standard-json.md`)
├── HANDOFF.md       ← status, remaining work, normalizations awaiting approval
├── scripts/, qa/    ← tools (copied from the plugin; rerunning setup.sh refreshes them)
├── qa/out/          ← full output of the checks and the gate (read with grep or a line range)
├── qa/review_conclusions.tsv ← phase 4b: one conclusion per REVIEW line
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

## Orchestration: one Coordinator, one agent per phase, unattended

Recommended (Claude Code, desktop app or CLI): open **one Coordinator session** (Sonnet 5.5, medium) and type:

```
/struct-pdf-to-word:coordinate-standard "<file.pdf>"
```

The Coordinator:
1. Runs `setup.sh`, then asks **every decision once, at the start**: the library folder (and whether to back up and replace files already there), whether to keep the normalizations of part (b), and whether to keep suspected source errors of part (c) verbatim or fix obvious typos. The answers go in `HANDOFF.md` under `## Run decisions`.
2. Runs each phase as one of the plugin's **background agents**, with the model and effort from the table in `WORKFLOW.md` section 1, and starts the next phase itself as soon as the gate passes. Long standards run phases 2, 3a, 3b and 4b in page-range chunks and phase 5 as parallel parts. Nobody has to click anything between phases.
   - Not `start_session`: the desktop app does not let a session start sessions on its own turns, only show cards for the user to click.
3. After each agent, **runs the gate itself** (`qa/gate.py <phase>`) and does not trust the agent's report.
   - Not passing: sends the defects back to that same agent.
   - Failing twice: stops and tells you (with a push notification where available).
4. Runs a **completely fresh** independent review agent (phase 5).
   - Findings in part (a): sends them back to phase 4a to fix, then has the reviewer re-check exactly what was fixed.
   - Parts (b) and (c): applies the decisions from step 1; changes go through phase 4a and a re-check the same way.
5. Runs phase 6 to file the result, then reports where the Word file is and what was done with each (b)/(c) item, so you can reverse any of them, and how many turns and tokens each agent used (`qa/usage.py`, also written to `HANDOFF.md` → `## Usage`).

The Coordinator stays small: it runs on Sonnet (medium), keeps its own turns short, and sends work outside the conversion (a plugin fix, a release, an ad-hoc layout tweak) to a new session instead of doing it itself. On TCVN 5574 the Coordinator ran on Opus for 272 turns, 22 % of the whole run, because plugin fixes and a release were done inside it.

Token use of a run (or of any Claude Code folder) can be measured at any time:

```bash
venv/bin/python qa/usage.py [--since 2026-12-07] [--tools]
```

It reads the transcripts Claude Code keeps for the work folder (`~/.claude/projects/<work folder path with every other character as "-">`, the Coordinator's agents under `<session>/subagents/`) and prints one row per session or agent: model, turns, context at the start and at the peak, input (cache reads), output, images; `--handoff` writes the table into `HANDOFF.md` → `## Usage`.

For a run without stops, use a permission mode that does not ask before every edit or command (auto mode, or accept edits), and keep the Mac awake. Word may ask once for access to a folder it has not saved into before.

The Coordinator **never edits content itself**. Phases run **one after another**, because phases 1–4 all edit `ex/src.txt`; only the read-only review parts of phase 5 run side by side.

You can still run each phase by hand with `/struct-pdf-to-word:convert-standard "<work folder>"`.
