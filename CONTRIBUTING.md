# Contributing to struct-pdf-to-word

Thank you for helping. The goal of this project is simple to state and hard to do: **turn a PDF into a clean, standard Word document without changing its content, and prove it**. Every contribution, from a one-line bug report to a new OCR pipeline, moves it closer.

This guide covers what to contribute, the rules every change must keep, how branches and releases work, and how to test a change. Coding agents working on the repository also read [AGENTS.md](AGENTS.md).

## Contents

- [Ways to help](#ways-to-help)
- [Copyright of source documents](#copyright-of-source-documents)
- [The rules that must not change](#the-rules-that-must-not-change)
- [Branches and pull requests](#branches-and-pull-requests)
- [Development setup](#development-setup)
- [Checks](#checks)
- [Testing a change to the tools](#testing-a-change-to-the-tools)
- [Where things live](#where-things-live)
- [Code and documentation style](#code-and-documentation-style)
- [Adding a new pipeline](#adding-a-new-pipeline)
- [Changelog](#changelog)
- [Releasing](#releasing)
- [Pull request checklist](#pull-request-checklist)

## Ways to help

- **Report a conversion problem** with the "Conversion problem" issue template: the document number, the page, what the source shows and what the Word file shows, with a small screenshot of the area.
- **Report a bug** in a script, skill, agent or install step with the "Bug report" template.
- **Propose a feature**, a new check or a new document type with the "Feature request" template. For a large change (a new pipeline, OCR, Windows support) open an issue first, so the design is agreed before the code.
- **Send the lessons of a real conversion.** After a successful run the Coordinator offers to open this pull request for you from the lessons it collected; see [`reference/feedback.md`](plugins/struct-pdf-to-word/skills/convert-standard/reference/feedback.md).
- **Improve the tools**: better extraction, a new automatic check, one manual step fewer.
- **Improve the skills and the workflow**: clearer instructions, a lesson written for any document.
- **Pick an item** from the [roadmap](ROADMAP.md) or an issue labelled `good first issue` or `help wanted`.

All issue templates are at <https://github.com/nhutruong-struct/struct-pdf-to-word/issues/new/choose>.

## Copyright of source documents

Standards and most technical documents are copyrighted, and this repository is public. **Never commit or attach**:

- a source PDF;
- a converted `.docx` or `.pdf`;
- a work folder or any part of it (`ex/`, `src.txt`, `tables.json`, `HANDOFF.md`, `REVIEW_REPORT.md`, crop sheets);
- more than a few words of a document's text.

Use instead the document number and page, a small screenshot of the affected area, and a **synthetic example** you made yourself: a formula such as `$μ$= 0,01`, a two-row table you typed, or a test PDF you exported from your own Word or LaTeX file. `.gitignore` already excludes `*.pdf`, `*.docx` and `*- work/` folders; do not force-add them.

## The rules that must not change

Every change has to keep these four rules. A pull request that weakens one of them will not be merged.

1. **Content is verbatim.** Wording, equations, tables, symbols and numbers stay exactly as in the source. Empty cells stay empty. Inconsistent spelling stays.
2. **No silent changes.** Any automatic transformation of content (splitting glued words, replacing a look-alike letter) must be reported so it ends up in part **(b)** of the report for the user to approve. Suspected source errors go into part **(c)** and are never fixed without the user's decision.
3. **Checks over trust.** If something can be checked by a script, the check belongs in `qa/` and in `qa/gate.py`. A report from an agent is not evidence; the gate is. A reviewer never edits the document it reviews.
4. **Independent review.** The review (phase 5) always runs in a different session or agent from the one that built the file.

## Branches and pull requests

- **`develop`** is the default branch. All work lands there through pull requests.
- **`master`** holds released versions only. It changes only through a release pull request from `develop`, and every release tag points at a merge commit on it.
- **Always a pull request.** Both branches reject direct pushes, maintainers and admins included (branch protection with `enforce_admins`). Branch from `develop` with a prefix that says what the change is: `feature/…`, `fix/…` or `docs/…`, and open the pull request back into `develop`.
- CI (`.github/workflows/ci.yml`) runs on every pull request and on pushes to `develop` and `master`: the repository checks, an install of the tool dependencies, and a shell syntax check of every `*.sh` file. Its `validate` job is a required status check on both branches, so a pull request cannot merge until it passes.
- Keep one topic per pull request. A tool change and its documentation go together; an unrelated fix gets its own branch.

## Development setup

```bash
git clone https://github.com/nhutruong-struct/struct-pdf-to-word.git
```

```bash
cd struct-pdf-to-word
```

The clone checks out `develop`. Load the plugin from your clone without installing it:

```bash
claude --plugin-dir plugins/struct-pdf-to-word
```

For Codex, add the clone as a local marketplace:

```bash
codex plugin marketplace add ./
```

To run the tools you need what the plugin needs: macOS with Microsoft Word for the build and PDF export, and Python 3.9+. The repository checks below need only Python.

## Checks

Run both before every pull request, from the repository root:

```bash
python3 tools/validate.py
```

```bash
claude plugin validate . && claude plugin validate plugins/struct-pdf-to-word
```

`tools/validate.py` (also run by CI) checks that:

- every manifest parses as JSON, and the plugin name and version agree across the Claude manifest, the portable manifest and both marketplaces;
- the marketplace sources point at the plugin folder;
- each skill has front matter with `name` equal to its folder name and a `description`;
- each agent has front matter with `name` equal to its file name, a `description`, a `model` and a `tools` allowlist;
- every phase has its file in `convert-standard/phases/`, and every `phases/` or `reference/` file the docs name exists;
- every Python file in the plugin compiles;
- the `## (a)`, `## (b)`, `## (c)` headings that `qa/gate.py` looks for are still in the `HANDOFF.md` template.

`claude plugin validate` currently passes with one warning: the plugin has no icon (on the [roadmap](ROADMAP.md)).

## Testing a change to the tools

Test on a PDF you own, or a synthetic one, in a work folder **outside** the repository, and never on the only copy of a finished work folder.

1. Make a **copy** of a work folder (or create a new one with `setup.sh`):

   ```bash
   cp -R "<work folder>" "<scratch folder>/test - work"
   ```

2. Refresh the tools in the copy from your clone. `setup.sh` replaces `scripts/` and `qa/*.py` and never touches `ex/`, `standard.json`, `HANDOFF.md` or the data in `qa/` (`review_conclusions.tsv`, `qa/out/`, sheets):

   ```bash
   zsh plugins/struct-pdf-to-word/skills/convert-standard/tools/setup.sh "<scratch folder>/test - work/src.pdf" "<scratch folder>/test - work"
   ```

3. Run the affected step and the gates of the phases it touches, from the copy:

   ```bash
   venv/bin/python qa/gate.py 4a
   ```

4. Say in the pull request what you ran it on (document number and pages, or the synthetic PDF) and the gate result. Never attach the file.

A change to `build.py` or `finalize.sh` needs Word; say so if you could only test part of it.

## Where things live

Paths below `…/convert-standard/` are in `plugins/struct-pdf-to-word/skills/convert-standard/`.

| Path | Content |
|---|---|
| `.claude-plugin/marketplace.json` | Claude Code marketplace |
| `.agents/plugins/marketplace.json` | Codex marketplace |
| `plugins/struct-pdf-to-word/.claude-plugin/plugin.json` | Claude Code manifest |
| `plugins/struct-pdf-to-word/plugin.json` | Portable manifest (Codex and others) |
| `plugins/struct-pdf-to-word/skills/*/SKILL.md` | The three skills: `convert-standard` (phases 0–4 and 6), `coordinate-standard` (the Coordinator), `review-standard` (phase 5) |
| `plugins/struct-pdf-to-word/agents/*.md` | The Coordinator's agents: `standard-phase-sonnet`, `standard-phase-opus`, `standard-reviewer` |
| `…/convert-standard/WORKFLOW.md` | The workflow's entry point: phases and gate (section 1), verbatim rules (2), context budget (3), index (4) |
| `…/convert-standard/phases/phase-<N>.md` | One file per phase (`0`, `1`, `2`, `3a`, `3b`, `4a`, `4b`, `5`, `6`): what to do and its gate |
| `…/convert-standard/reference/` | `src-syntax.md`, `standard-json.md`, `lessons.md`, `running.md` (setup and orchestration), `feedback.md` (lessons back to the plugin) |
| `…/convert-standard/tools/setup.sh` | Creates or refreshes a work folder |
| `…/convert-standard/tools/requirements.txt` | Pinned Python dependencies |
| `…/convert-standard/tools/templates/` | `standard.json` and `HANDOFF.md` templates |
| `…/convert-standard/tools/scripts/` | Extraction (`extract.py`, `conv.py`, `clean.py`), settings (`stdcfg.py`), build (`build.py`), Word automation (`finalize.sh`), figures (`merge_figs.py`), regex sweeps (`sweep.py`), image helpers (`zoom.py`, `pages.py`, `side.py`, `side2.py`, `grid.py`, `sheet.py`) |
| `…/convert-standard/tools/qa/` | The phase gate (`gate.py`) and the checks: `structure.py`, `spacing.py`, `charset.py`, `greek.py`, `greekctx.py`, `eqsheet.py`, `tabcmp.py`, `tabwords.py`, `textdiff.py`; review helpers `reviewsheet.py`, `review_merge.py`; `outfile.py` (check output to `qa/out/`); `usage.py` (tokens per session and agent) |
| `tools/validate.py` | Repository checks (see [Checks](#checks)) |
| `.github/` | CI, issue templates, pull request template |

## Code and documentation style

- **Language.** Code, comments, docs, skills, commit messages, issues and pull requests are in **English**. Agents reply to the user in the user's language.
- **Vietnamese keywords in code are data.** Strings such as `Bảng`, `Hình`, `Phụ lục`, `CHÚ THÍCH`, `tiếp theo`, `kết thúc` and letter ranges such as `À-ỹđ` match the source documents. Never translate them.
- **Stable interfaces.** Skills and the Coordinator parse these; change them only with a major version:
  - `qa/gate.py` output: `CHECK <name>: PASS | FAIL | MANUAL | ACCEPTED` lines and a last line `GATE <n>: PASS | FAIL`;
  - the `## (a)`, `## (b)`, `## (c)` headings of `HANDOFF.md` and `REVIEW_REPORT.md`;
  - the `REVIEW` line ids of `textdiff.py` (`[r1a2b3c]`) and the columns of `qa/review_conclusions.tsv`;
  - the folder names `scripts`, `qa`, `ex`, `img`, used directly by the code.
- **Check scripts keep the context small.** A new check calls `outfile.capture(name, problem, summary)` (`qa/outfile.py`) before it prints anything, prints its counts and the first problem lines, writes the full list to `qa/out/<check>.txt` and prints everything with `--all`. `gate.py` runs it with `--all`. A new visual comparison shows crops, not whole pages.
- **Python** 3.9+, standard library plus the pinned dependencies in `tools/requirements.txt`. Scripts run from the work folder with `venv/bin/python` and find the work folder from their own path, not from the current directory.
- **Shell** scripts are zsh (`#!/bin/zsh`); CI checks them with `zsh -n`.
- **Skills** keep `name` equal to their folder name and a `description` that says what the skill does and when to use it. **Agents** keep a `tools` allowlist with only the tools they use.
- **Workflow docs.** A rule every phase shares goes into `WORKFLOW.md` sections 1–3; a rule for one phase goes into that phase's file; syntax and settings go into `reference/`. A lesson from a real conversion goes into `reference/lessons.md` under the document it came from, as one short bullet written for any document, or better, into a new check or option.
- **Writing.** Short sentences, concrete examples, no marketing. Commands in fenced code blocks, one command per block.

## Adding a new pipeline

For example scanned PDFs. Discuss it in an issue first. The expected shape:

- a new skill folder next to `convert-standard` (for example `skills/convert-scan/`) with its own `SKILL.md`;
- reuse the work folder, `HANDOFF.md`, the `src.txt` syntax, `build.py` and `qa/` wherever possible, so every pipeline ends in the same build, the same gates and the same independent review;
- phase 0 of `convert-standard` routes to the new pipeline when the PDF has no text layer;
- what the new pipeline cannot be sure of (low OCR confidence) becomes a `REVIEW` line, so the review still checks it;
- new checks get an entry in `qa/gate.py`.

## Changelog

[`CHANGELOG.md`](CHANGELOG.md) follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), so every release shows at a glance what is new, what improved and what was fixed. **Every pull request adds its line** under the right heading of the `## Unreleased` section at the top (create the heading if it is not there yet):

| Heading | For |
|---|---|
| `### Added` | New features, scripts, options, checks |
| `### Changed` | Improvements to existing behaviour; docs and workflow changes |
| `### Fixed` | Bugs |
| `### Removed`, `### Deprecated`, `### Security` | Only when needed |

Write one bullet per change, in English, saying what changed and why, with the file or command it concerns and a measurement where there is one (for example "On TCVN 5574 the `REVIEW` lines fell from 405 to 356"). A pull request that mixes a fix and a feature gets one line under each heading. Never put a version number in the section yourself: the release does that.

## Releasing

Maintainers only. Releases follow [semantic versioning](https://semver.org/): a renamed skill, a changed `src.txt` syntax, a changed `standard.json` key or a changed gate or report format is a major version.

1. On a branch from `develop`, bump the version in **all three** manifests: `plugins/struct-pdf-to-word/.claude-plugin/plugin.json`, `plugins/struct-pdf-to-word/plugin.json`, and the plugin entry in `.claude-plugin/marketplace.json`. `tools/validate.py` fails if they differ.
2. In `CHANGELOG.md`, rename `## Unreleased` to `## X.Y.Z – YYYY-MM-DD`, add a one-line summary under it if the release has a theme, check that every line sits under the right heading, and start a new empty `## Unreleased` section above it.
3. Merge that pull request into `develop`.
4. Open the **release pull request** from `develop` into `master`, titled with the version, and merge it when CI passes.
5. Tag the **merge commit on `master`** and push the tag:

   ```bash
   git fetch origin && git tag vX.Y.Z origin/master && git push origin vX.Y.Z
   ```

6. Create the GitHub release from the tag. Its notes are the version's `CHANGELOG.md` section **verbatim** (summary line and `###` headings, without the `## X.Y.Z` line itself), extracted rather than retyped:

   ```bash
   awk -v v="X.Y.Z" 'index($0, "## " v " ") == 1 {f=1; next} /^## /{f=0} f' CHANGELOG.md > release-notes.md
   ```

   ```bash
   gh release create vX.Y.Z --title vX.Y.Z --notes-file release-notes.md && rm release-notes.md
   ```

Users on `@master` get the release with `claude plugin marketplace update struct-pdf-to-word`.

## Pull request checklist

The [pull request template](.github/pull_request_template.md) has a short version of this list.

- [ ] Branched from `develop`, pull request into `develop` (release pull requests: `develop` into `master`).
- [ ] `python3 tools/validate.py` and `claude plugin validate .` pass.
- [ ] The four rules above still hold; any new automatic content change is reported to part (b).
- [ ] `WORKFLOW.md`, `phases/`, `reference/`, `SKILL.md` and `README.md` updated if behaviour changed.
- [ ] Tested on a copy of a work folder or a synthetic PDF; the pull request says which (document number and pages, never the file).
- [ ] A line under the right heading of `## Unreleased` in `CHANGELOG.md` (`Added`, `Changed` or `Fixed`).
- [ ] Release pull requests only: version bumped in the three manifests and `## Unreleased` renamed to the version.
- [ ] No copyrighted document content in the diff.
