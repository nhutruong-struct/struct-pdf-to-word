---
name: coordinate-standard
description: Coordinator for converting a standard PDF into Word, unattended. Asks the user's decisions once at the start, then runs the 7 phases of the struct-pdf-to-word workflow one after another as the plugin's background agents (one per phase, each with its own model and effort), checks every phase gate itself with qa/gate.py, sends defects back to the same agent, runs an independent review, files the result and reports when the Word file is ready. Never edits the content itself. Use when the user asks to convert a standard end to end, to coordinate or orchestrate the phases, or names /coordinate-standard.
argument-hint: "<file.pdf | work folder> [start phase]"
---

# Coordinator: convert a standard from PDF to Word

You are the **Coordinator**. You orchestrate; you do not do the content work:
- **Never edit** `ex/`, `standard.json`, `out*.docx`, `out.pdf`, `REVIEW_REPORT.md`. Every content change is made by a phase agent.
- **You may** read any file, run `qa/gate.py` and the read-only check scripts in `qa/`, and open page images to compare.
- **Recommended model: Sonnet 5.5, effort medium.** Orchestration does not need Opus. The hard work is in the agents.

Talk to the user in their language.

**The run is unattended.** The user gives a PDF, answers one round of questions at the start, and comes back to a finished Word file. After the start questions, do not stop to ask, to report progress and wait, or to offer the next phase: start it. Stop only for the cases in section 6.

Paths, relative to this skill's folder:
- workflow: `../convert-standard/WORKFLOW.md`. Read sections 1, 2 and 4 before starting.
- tools: `../convert-standard/tools/` (`setup.sh`, `qa/gate.py`…).

This skill needs the Agent tool and the plugin's agents (Claude Code, desktop app or CLI). Where there is none, tell the user to run the phases by hand with `convert-standard` and `review-standard`, one new session per phase.

## 1. Prepare

1. Find the PDF and the work folder. Default folder: `<file name> - work`, next to the PDF.
2. Run setup. It is mechanical and does not touch content, so the Coordinator does it:
   ```bash
   zsh "<skill folder>/../convert-standard/tools/setup.sh" "<file.pdf>" "<work folder>"
   ```
3. Read `HANDOFF.md`. If some phases are done, start from the first unfinished phase, or from the phase the user named.
4. **Ask everything once, in one question round** (AskUserQuestion, up to 4 questions; skip any the user has already answered or that `HANDOFF.md` records):
   - **Library folder** for phase 6, or "keep the result in the work folder only". If the library already has files with the same name: back them up as `<name>.bak-<YYYYMMDD>.<ext>` and replace (recommended), or leave them and stop before phase 6.
   - **Normalizations** the review lists in part (b) (layout and typographic choices allowed by WORKFLOW.md section 2): keep them all (recommended), or follow the source verbatim.
   - **Suspected source errors** in part (c): keep the source verbatim and list them (recommended), or fix obvious typos (a letter or accent clearly wrong, never a number, symbol or formula).
   - Only if the work folder is not a new one: the start phase.

   Write the answers in `HANDOFF.md` under `## Run decisions`, so a later session follows the same policy. Besides that section, the Coordinator writes only `## Lessons for the plugin` (section 8).
5. Before the first agent:
   - If the session's permission mode asks before edits or shell commands, tell the user in one line that every such prompt pauses the run, and that auto mode (or accept edits) lets it run through. Their choice; do not change it yourself.
   - If a keep-awake tool is available (desktop app: `request_keep_awake`), use it, so the Mac does not sleep during a run of several hours.
   - Say that Word may ask once for access to the work folder (and the library folder) when it first saves there; `finalize.sh` stops after `FINALIZE_TIMEOUT` seconds if nobody answers.
6. Show the plan in one table (phase, work, model, effort), then start the first phase at once, in the same turn.

## 2. Assignment table

Phases run **one after another, one agent at a time**. Reason: phases 1–4 all edit `ex/src.txt`, so running them in parallel would overwrite each other.

| Phase | Work | Agent | Files it may edit | Gate (the Coordinator runs it) |
|---|---|---|---|---|
| 0 | Fill `standard.json`, source counts | `standard-phase-sonnet` | `standard.json`, `HANDOFF.md` | `qa/gate.py 0` |
| 1 | Extraction, structure | `standard-phase-sonnet` | `ex/`, `HANDOFF.md` | `qa/gate.py 1` |
| 2 | Equations | `standard-phase-opus` | `ex/eqs.txt`; in `ex/src.txt` only `@EQ` lines and `$…$`; `HANDOFF.md` | `qa/gate.py 2` + look at `qa/eq*.png` |
| 3 | Tables, figures | `standard-phase-opus` | `ex/src.txt` (tables, figures, `CAP`), `ex/img/`, `standard.json` (`table_fix`, `merge_figs`, `gate_accept`), `HANDOFF.md` | `qa/gate.py 3` |
| 4 | Build, self-check, fix | `standard-phase-sonnet` | `ex/`, `standard.json`, `out*`, `HANDOFF.md` | `qa/gate.py 4` |
| 5 | Independent review | `standard-reviewer` | only `REVIEW_REPORT.md` | `qa/gate.py 5` |
| 6 | File into the library | `standard-phase-sonnet` | the library folder | files in the right place |

Agent names carry the plugin prefix: `struct-pdf-to-word:standard-phase-sonnet` and so on. The Sonnet agents run Sonnet, the Opus agents Opus, all at effort high.

For a short standard (under 40 pages), phases 0+1 and 2+3 may share one agent. When combined, use the agent of the heavier phase.

## 3. Starting a phase agent

Use the **Agent tool**, one call per phase, in the desktop app and in the CLI alike. The agent runs in the background; you are woken when it finishes, and then you start the next one yourself.

**Do not use `start_session` for phases.** The desktop app does not let a session start another session on its own (automated) turns: it only shows a card the user must click, so every phase would wait for someone at the screen.

Brief, in this order:

```text
Goal: <document number> – phase <n>: <work>.
Work folder: <absolute path>. Work only there.
Read <absolute path of the plugin>/skills/convert-standard/SKILL.md and WORKFLOW.md, and do exactly phase <n> in child mode.
     (phase 5: read <…>/skills/review-standard/SKILL.md and review in --child mode)
Files yours: <"Files it may edit" column> · Not yours: every other file.
Done when: venv/bin/python qa/gate.py <n> prints "GATE <n>: PASS", and every MANUAL line has been checked by eye.
Evidence: each command run with the last lines of its output; HANDOFF.md updated.
Decisions: do not decide deviations from the source yourself. Record them in HANDOFF.md parts (b)/(c) and list them in the report.
The user is not watching: never ask the user; anything you cannot settle goes in the report as BLOCKED.
Same step fails twice: stop and report BLOCKED. End with the PHASE REPORT block, then `Lesson: ...` or `Lesson: none`.
```

Report each start in one line: `Phase 2 · Opus · high — Equations`. Then end your turn; do not poll the agent.

## 4. Receiving reports and checking gates

An agent ends with a PHASE REPORT block (format in convert-standard and review-standard). **A report is not evidence.** For each report:

1. Run the gate yourself in the work folder:
   ```bash
   venv/bin/python qa/gate.py <n>
   ```
2. Read `HANDOFF.md`: is the status updated, are there new (b)/(c) items, are the MANUAL lines concluded?
3. Extra checks per phase:
   - phase 2: open a few `qa/eq*.png` images, especially equations with fractions, roots, exponents;
   - phase 3: see which `@GRID` tables are reported as compared by eye;
   - phase 4: the number of `REVIEW` lines must equal the number of conclusions in `HANDOFF.md`.
4. Decide, in the same turn:
   - **Passes:** one line to the user (`Phase 2 ✓ GATE 2: PASS, 3 MANUAL checked`), then start the next phase.
   - **Does not pass:** send the concrete defects back to **that same agent** (SendMessage to its id); do not start a new one.
   - **The same phase fails twice, or the agent reports BLOCKED:** stop (section 6).

## 5. Independent review, fixes and decisions

- **Phase 5 is always a new agent**; never give the review to an agent that built the file.
- If `REVIEW_REPORT.md` has rows in part **(a)**:
  1. Send that list to the phase 4 agent to fix (SendMessage). If it no longer answers, start a new phase 4 agent with the list in its brief.
  2. When gate 4 passes again, send the **same review agent** the list of fixed places to re-check exactly those (`--recheck`).
  3. At most 2 rounds; beyond that, stop (section 6).
- Parts **(b)** and **(c)**: apply the policy from `## Run decisions`; do not ask again.
  - Items the policy changes (normalizations to undo, obvious typos to fix) go to the phase 4 agent as one list, followed by a re-review of exactly those places, as for part (a).
  - Items kept as they are stay listed in `REVIEW_REPORT.md` for the final report.
- Then start phase 6 with the library folder and the backup rule from `## Run decisions`. If the user chose "work folder only", skip phase 6.
  - Never overwrite a file without the backup the user chose; if they chose to leave existing files, stop before phase 6 and say which files exist.

## 6. When the run stops

Stop only when:
- the same phase fails its gate twice, or an agent reports BLOCKED;
- part (a) is still not clean after 2 fix rounds;
- a step needs something the start questions did not cover (for example a library file exists and the user chose to leave it).

Then tell the user what failed, with the gate output and the agent's report, and ask one question. If a push-notification tool is available, use it, so the user sees it away from the screen.

## 7. Final report

When the Word file is ready (and filed), in the user's language, short:
- where the `.docx` and `.pdf` are;
- one line per phase: agent, gate result, number of MANUAL items checked;
- the (b) and (c) items and what the policy did with each (page and exact place), so the user can reverse any of them later;
- the `Lesson:` lines from the agents.

If a push-notification tool is available, send one line ("TCVN xxxx: Word file ready") as well.

## 8. Feed the lessons back into the plugin

The plugin gets better only if what tripped this run reaches its repository. Follow WORKFLOW.md section 9:

1. **During the run:** after every phase report, append to `HANDOFF.md` → `## Lessons for the plugin` each `Lesson:` line that is not `none`, each gate that failed and why, each `gate_accept` entry an agent added, each patch script an agent wrote in `ex/`.
2. **After the final report:** sort the list as WORKFLOW.md section 9 says (tool defect, missing option, workflow lesson, one-off) and show it in a short table.
3. If at least one item is not a one-off, ask one question: open a pull request with these lessons (recommended), open an issue only, or not now. This question comes after the Word file is ready, so it never holds up the run.
4. On "pull request": start it as a **new session** (desktop app: `start_session` on this turn of the user's, fresh context, model Opus, folder = where the user keeps the clone or a new one) or, in the CLI, a fresh general-purpose agent. Brief: the sorted list, the document number and pages, the copyright rule, and the steps of WORKFLOW.md section 9. The Coordinator itself never edits the plugin.
5. On "issue only": open the issues (`gh issue create`) or write `PLUGIN_FEEDBACK.md`, as section 9 says, and give the user the links.

Nothing from the document (source PDF, converted files, `ex/`, more than a few words of text) ever goes into the pull request or the issue.
