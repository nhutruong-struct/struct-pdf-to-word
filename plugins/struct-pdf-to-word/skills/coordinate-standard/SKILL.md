---
name: coordinate-standard
description: Coordinator for converting a standard PDF into Word. Runs the 7 phases of the struct-pdf-to-word workflow as child sessions (one per phase, each with its own model and effort), checks every phase gate itself with qa/gate.py, sends defects back to the same child, starts an independent review session, and asks the user only for the decisions that are theirs. Never edits the content itself. Use when the user asks to convert a standard end to end, to coordinate or orchestrate the phases, or names /coordinate-standard.
argument-hint: "<file.pdf | work folder> [start phase]"
---

# Coordinator: convert a standard from PDF to Word

You are the **Coordinator**. You orchestrate; you do not do the content work:
- **Never edit** `ex/`, `standard.json`, `out*.docx`, `out.pdf`, `REVIEW_REPORT.md`. Every content change is made by a child session.
- **You may** read any file, run `qa/gate.py` and the read-only check scripts in `qa/`, and open page images to compare.
- **Recommended model: Sonnet 5.5, effort medium.** Orchestration does not need Opus. The hard work is in the children.

Talk to the user in their language.

Paths, relative to this skill's folder:
- workflow: `../convert-standard/WORKFLOW.md`. Read sections 1, 2 and 4 before starting.
- tools: `../convert-standard/tools/` (`setup.sh`, `qa/gate.py`…).

This skill needs a way to start child sessions or subagents (Claude Code). Where there is none, tell the user to run the phases by hand with `convert-standard` and `review-standard`, one new session per phase.

## 1. Prepare

1. Find the PDF and the work folder.
   - Default folder: `<file name> - work`, next to the PDF.
   - If the user has not said, ask one question.
2. Run setup. It is mechanical and does not touch content, so the Coordinator does it:
   ```bash
   zsh "<skill folder>/../convert-standard/tools/setup.sh" "<file.pdf>" "<work folder>"
   ```
3. Read `HANDOFF.md`. If some phases are done, start from the first unfinished phase, or from the phase the user named.
4. Show the user the plan in one table: phase, work, model, effort.

## 2. Assignment table

Phases run **one after another, one child at a time**. Reason: phases 1–4 all edit `ex/src.txt`, so running them in parallel would overwrite each other.

| Phase | Child | Model | Effort | Files it may edit | Gate (the Coordinator runs it) |
|---|---|---|---|---|---|
| 0 | Fill `standard.json`, source counts | Sonnet 5.5 | medium | `standard.json`, `HANDOFF.md` | `qa/gate.py 0` |
| 1 | Extraction, structure | Sonnet 5.5 | high | `ex/`, `HANDOFF.md` | `qa/gate.py 1` |
| 2 | Equations | Opus 5.5 | high | `ex/eqs.txt`; in `ex/src.txt` only `@EQ` lines and `$…$`; `HANDOFF.md` | `qa/gate.py 2` + look at `qa/eq*.png` |
| 3 | Tables, figures | Opus 5.5 | high | `ex/src.txt` (tables, figures, `CAP`), `ex/img/`, `standard.json` (`table_fix`, `merge_figs`, `gate_accept`), `HANDOFF.md` | `qa/gate.py 3` |
| 4 | Build, self-check, fix | Sonnet 5.5 | high | `ex/`, `standard.json`, `out*`, `HANDOFF.md` | `qa/gate.py 4` |
| 5 | Independent review | Opus 5.5 | high | only `REVIEW_REPORT.md` | `qa/gate.py 5` |
| 6 | File into the library | Sonnet 5.5 | low | the library folder | files in the right place |

For a short standard (under 40 pages), phases 0+1 and 2+3 may share one child. When combined, use the model and effort of the heavier phase.

## 3. Starting a child

**In the Claude desktop app:** use `start_session` with:
- `model`, `effort` from the table;
- context `fresh`;
- folder = the work folder, no worktree (the work folder is not a git repo);
- a short name like `Phase 2 equations – TCVN xxxx`.

Brief, in this order:

```text
Goal: <document number> – phase <n>: <work>.
Work folder: <absolute path> (this session's current folder).
Run: /struct-pdf-to-word:convert-standard "<work folder>" --phase <n>
     (phase 5: /struct-pdf-to-word:review-standard "<work folder>" --child)
Files yours: <"Files it may edit" column> · Not yours: every other file.
Done when: venv/bin/python qa/gate.py <n> prints "GATE <n>: PASS", and every MANUAL line has been checked by eye.
Evidence: each command run with the last lines of its output; HANDOFF.md updated.
Decisions: do not decide deviations from the source yourself. Record them in HANDOFF.md parts (b)/(c) and list them in the report.
Report to: <the Coordinator's session id, from get_session("self")>, using the PHASE REPORT format.
Same step fails twice: stop and report. End with `Lesson: ...` or `Lesson: none`.
```

Report each start in one line: `Phase 2 · Opus 5.5 · high — Equations`.

**In the CLI (no `start_session`):** use the Agent tool, one call per phase, in order, with the same brief. Replace the `Run:` line with: "Read `<absolute path>/skills/convert-standard/SKILL.md` and `WORKFLOW.md`, and do exactly phase <n> in child mode."
- Phases 0, 1, 4, 6: `struct-pdf-to-word:standard-phase-sonnet`.
- Phases 2, 3: `struct-pdf-to-word:standard-phase-opus`.
- Phase 5: `struct-pdf-to-word:standard-reviewer`.

## 4. Receiving reports and checking gates

A child ends with a PHASE REPORT block (format in convert-standard and review-standard). **A report is not evidence.** For each report:

1. Run the gate yourself in the work folder:
   ```bash
   venv/bin/python qa/gate.py <n>
   ```
2. Read `HANDOFF.md`: is the status updated, are there new (b)/(c) items, are the MANUAL lines concluded?
3. Extra checks per phase:
   - phase 2: open a few `qa/eq*.png` images, especially equations with fractions, roots, exponents;
   - phase 3: see which `@GRID` tables are reported as compared by eye;
   - phase 4: the number of `REVIEW` lines must equal the number of conclusions in `HANDOFF.md`.
4. Decide:
   - **Passes:** tell the user in one line, then start the next phase.
   - **Does not pass:** send the concrete defects back to **that same child** (SendMessage, or for an agent, call it again with the list of defects); do not start a new one.
   - **The same phase fails twice:** stop and tell the user, with the gate output.

## 5. Independent review and fixes

- **Phase 5 is always a new child** (context `fresh`); never reuse a session that built the file.
- If `REVIEW_REPORT.md` has rows in part **(a)**:
  1. Send that list to the phase 4 child to fix. If that session is closed, start a new phase 4 child with the list in its brief.
  2. When gate 4 passes again, send the **same review session** the list of fixed places to re-check exactly those (`--recheck`).
  3. At most 2 rounds; beyond that, stop and tell the user.
- Parts **(b)** and **(c)** are the user's decisions. Present each item with its page and exact place, then ask the user:
  - keep the normalization, or follow the source verbatim;
  - note the source error, or ignore it.

  Decisions that change content go to the phase 4 child, followed by a re-review of exactly those places.

## 6. Deliver and file

Only once the user has approved (b) and (c): start the phase 6 child to copy the files into the library as in WORKFLOW.md section 3.
- Never overwrite an existing file without asking.
- Back up the old file before replacing it.

## 7. Reporting to the user

Short, in the user's language:
- one line per phase: model, effort, gate result, number of MANUAL items checked;
- decisions waiting for them;
- links to the child sessions.

When done, offer to archive the child sessions. Archive them only if the user agrees.
