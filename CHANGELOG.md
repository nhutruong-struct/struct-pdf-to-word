# Changelog

All notable changes to this project are listed here. The project uses [semantic versioning](https://semver.org/).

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
