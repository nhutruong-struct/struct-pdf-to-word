# Contributing to struct-pdf-to-word

Thank you for helping. The goal of this project is simple to state and hard to do: **turn any PDF into a clean, standard Word document without changing its content**. Every contribution, from a one-line bug report to a new OCR pipeline, moves it closer.

## Ways to help

- **Report a conversion problem.** Use the "Conversion problem" issue template. Give the document number, the page, what the source shows and what the Word file shows, with a small screenshot of the area.
- **Report a bug** in a script, skill or install step ("Bug report" template).
- **Propose a feature** or a new document type ("Feature request" template). For large changes (a new pipeline, OCR, Windows support), open an issue first so we can agree on the design.
- **Improve the tools**: better extraction, new automatic checks, fewer manual steps.
- **Improve the skills and the workflow**: clearer instructions, a lesson learned from a real conversion. After a successful conversion the Coordinator offers to open this pull request for you from the lessons it collected (`reference/feedback.md`).
- **Pick an item from the [roadmap](ROADMAP.md)** or an issue labelled `good first issue` / `help wanted`.

## Copyright of source documents

Standards and most technical documents are copyrighted. **Never commit or attach** a source PDF, a converted .docx/.pdf, or large extracts of their text. Use:
- the document number and page;
- a small screenshot of the affected area;
- a synthetic test PDF you made yourself.

## The rules that must not change

Any change has to keep these rules. A pull request that weakens them will not be merged.

1. **Content is verbatim.** Wording, equations, tables, symbols and numbers stay exactly as in the source. Empty cells stay empty. Inconsistent spelling stays.
2. **No silent changes.** Any automatic transformation of content (for example splitting glued words or fixing a misread character) must be reported so it ends up in part **(b)** of the report for the user to approve. Suspected source errors go into part **(c)** and are never fixed.
3. **Checks over trust.** If a phase can be checked by a script, the check belongs in `qa/` and in `qa/gate.py`. A reviewer session never edits the document it reviews.
4. **Independent review.** The review (phase 5) always runs in a different session from the one that built the file.

## Branches

- `develop` is the default branch. All work lands here through pull requests.
- `master` holds released versions only. It is updated by a pull request from `develop` at release time, and every release tag points at it.
- Nobody pushes directly to `develop` or `master`, maintainers included: open a branch (`feature/…`, `fix/…`, `docs/…`) from `develop` and a pull request back into it.

## Development setup

```bash
git clone https://github.com/nhutruong-struct/struct-pdf-to-word.git
```

```bash
cd struct-pdf-to-word
```

Load the plugin from your clone without installing it:

```bash
claude --plugin-dir plugins/struct-pdf-to-word
```

For Codex, add the clone as a local marketplace:

```bash
codex plugin marketplace add ./
```

Run the repository checks before every pull request:

```bash
python3 tools/validate.py
```

```bash
claude plugin validate . && claude plugin validate plugins/struct-pdf-to-word
```

Testing a change to the tools: run the workflow on a PDF you own (or a synthetic one) in a work folder outside the repository. `setup.sh` copies `scripts/` and `qa/` from the plugin into the work folder; rerun it to pick up your changes (it never touches `ex/`, `standard.json` or `HANDOFF.md`).

## Where things live

| Path | Content |
|---|---|
| `plugins/struct-pdf-to-word/skills/convert-standard/WORKFLOW.md` | The workflow's entry point: phases, gate, verbatim rules, context budget |
| `.../convert-standard/phases/phase-<N>.md` | One file per phase: what to do and its gate |
| `.../convert-standard/reference/` | `src.txt` syntax, `standard.json`, lessons learned, setup and orchestration, feeding lessons back |
| `plugins/struct-pdf-to-word/skills/*/SKILL.md` | Skill instructions (what the agent reads) |
| `plugins/struct-pdf-to-word/agents/*.md` | Child agents used by the Coordinator in Claude Code |
| `.../convert-standard/tools/scripts/` | Extraction (`extract.py`, `clean.py`), build (`build.py`), Word automation (`finalize.sh`), image helpers |
| `.../convert-standard/tools/qa/` | Comparison checks and the phase gate (`gate.py`) |
| `.../convert-standard/tools/templates/` | `standard.json` and `HANDOFF.md` templates |
| `tools/validate.py` | Repository checks (manifests, versions, skill front matter, Python syntax) |

## Conventions

- **Language.** Code, comments, docs, skills, commit messages and pull requests are in English. Agents reply to the user in the user's language.
- **Vietnamese keywords in code are data.** Strings like `Bảng`, `Hình`, `Phụ lục`, `CHÚ THÍCH`, `tiếp theo`, `kết thúc` and the Vietnamese letter ranges in regular expressions match the source documents. Do not translate them.
- **Gate output format.** `qa/gate.py` prints `CHECK <name>: PASS | FAIL | MANUAL | ACCEPTED` and ends with `GATE <n>: PASS | FAIL`; it runs the check scripts with `--all` and parses their full output. Skills and the Coordinator depend on it; keep it stable. The same goes for the `## (a)`, `## (b)`, `## (c)` headings of the reports.
- **Folder names** `scripts`, `qa`, `ex`, `img` are used directly by the code.
- **Skills** keep their `name` equal to their folder name, and a `description` that says what the skill does and when to use it.
- **Python** 3.9+, dependencies pinned in `tools/requirements.txt`. Keep scripts runnable from the work folder with `venv/bin/python`.
- **A lesson from a real conversion** goes into `reference/lessons.md` (under the document it came from) as one short bullet written for any document, or better, into a new automatic check or option. A rule a phase must follow goes into that phase's file.
- **Keep agents' context small.** A new check prints its counts and first problem lines and writes the full list to `qa/out/<check>.txt` (`qa/outfile.py`); a new comparison shows crops, not whole pages; a phase reads only `WORKFLOW.md` and its own phase file.

## Adding a new pipeline (for example scanned PDFs)

Discuss it in an issue first. The expected shape:
- a new skill folder next to `convert-standard` (for example `skills/convert-scan/`), with its own `SKILL.md`;
- reuse the work folder, `HANDOFF.md`, the `src.txt` syntax, `build.py` and `qa/` wherever possible, so every pipeline ends in the same build and the same review;
- phase 0 of `convert-standard` should route to the new pipeline when the PDF has no text layer;
- new checks get a gate entry in `qa/gate.py`.

## Releasing

1. Bump the version in **all** of: `plugins/struct-pdf-to-word/.claude-plugin/plugin.json`, `plugins/struct-pdf-to-word/plugin.json`, and the entry in `.claude-plugin/marketplace.json`. `tools/validate.py` fails if they differ.
2. Add an entry to `CHANGELOG.md`.
3. Open a pull request from `develop` into `master`. After it is merged, tag the merge commit on `master` as `vX.Y.Z` and create a GitHub release named `vX.Y.Z`.

Use semantic versioning: a renamed skill, a changed `src.txt` syntax or a changed `standard.json` key is a major version.

## Pull request checklist

- [ ] `python3 tools/validate.py` passes.
- [ ] The verbatim rules above still hold; any new automatic content change is reported to part (b).
- [ ] Docs (`WORKFLOW.md`, `phases/`, `reference/`, `SKILL.md`, `README.md`) updated if behaviour changed.
- [ ] Tested on at least one real or synthetic PDF, and the PR says which (document number and pages, never the file).
- [ ] No copyrighted document content in the diff.
