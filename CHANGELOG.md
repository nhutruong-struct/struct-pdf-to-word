# Changelog

All notable changes to this project are listed here. The project uses [semantic versioning](https://semver.org/).

## 2.2.3 – 2026-12-07

- `scripts/merge_figs.py` works on figures with a legend: the group above the caption now takes `LEGH`/`LEG` lines (before, the search stopped at them and found no pieces), and the picture ends just above the first legend or note, which stay text. Sub-captions between the pieces go into the picture as before.
- `scripts/merge_figs.py` matches the caption with or without bold markup and skips continuation captions ("(tiếp theo)", "(kết thúc)"); the crop spans the text width of the actual page; the start text option works for any label, not only "Mặt bằng"; the new key and its rectangle are added to `rects.json` (so `textdiff.py` treats it as a figure); pieces on several pages, missing rectangles or an ambiguous caption stop with a clear message; a figure already merged is left alone, so rerunning is harmless.

## 2.0.3 – 2026-12-07

- `qa/gate.py` accepts `structure.py` differences checked by eye under `gate_accept` → `structure` → `{"<source> -> <docx>": "reason"}`, for example a heading number misprinted in the source that the user approved correcting. Accepted differences are shown as `ACCEPTED` and no longer counted.

## 2.0.2 – 2026-12-07

- `scripts/build.py` keeps the rows of a vertically merged table cell on one page. Word prints a merged cell's text only where it starts, so a page break inside the group left the cells on the next page empty.
- `scripts/build.py` widens table columns whose short entries (up to 12 characters, such as "1 200 min.") would wrap in Times New Roman, taking the room from columns with slack. Only column widths change, never text.

## 2.0.1 – 2026-12-07

- `qa/spacing.py` no longer reports a symbol and its subscript or superscript as glued words (`L_y` read as "Ly", `s_w/h_0`, `h_0/2`), in Word equations and in text runs with a subscript or superscript. A letter right after a script is still reported, since it may be a lost space.
- `qa/spacing.py` no longer reports a hyphen at a source line break (`4301-` / `1:1986`).
- `qa/gate.py` accepts spacing exceptions checked by eye: `gate_accept` → `spacing` → `{"<glued token>": "reason"}`, shown as `ACCEPTED`.

## 2.0.0 – 2026-12-07

First public release, as `struct-pdf-to-word`.

- Renamed the plugin from `standard-pdf-to-word` to `struct-pdf-to-word`. Commands are now `/struct-pdf-to-word:coordinate-standard`, `/struct-pdf-to-word:convert-standard` and `/struct-pdf-to-word:review-standard`.
- Published as a public repository with a Claude Code marketplace (`.claude-plugin/marketplace.json`) and a Codex marketplace (`.agents/plugins/marketplace.json`, portable `plugin.json`).
- Skills, agents, workflow, templates and script messages translated to English. Agents still talk to the user in the user's language, and the Vietnamese keywords the scripts match in source documents are unchanged.
- `HANDOFF.md` template in English; the `## (a)`, `## (b)`, `## (c)` report headings checked by `qa/gate.py` are unchanged.
- The standards library location in phase 6 is now the user's choice instead of a fixed path.
- Added README, contributing guide, roadmap, issue and pull request templates, and CI (`tools/validate.py`).

## 1.1.0 – 2026-12-07

- Coordinator skill (`coordinate-standard`) running each phase as a child session, with automatic gates (`qa/gate.py`).
- Child agents for the CLI.

## 1.0.0

- First internal version, distilled from the conversion of TCVN 2737:2023.
