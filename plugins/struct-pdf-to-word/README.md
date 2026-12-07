# struct-pdf-to-word (plugin)

This folder is the plugin that Claude Code and Codex install. It turns a technical standard from a text-layer PDF into a clean Word document with real equations, real tables, a cover, header and table of contents, plus a PDF exported from Word, while keeping every word, symbol and number verbatim. Every conversion goes through automatic comparison checks and an independent review session.

Skills:
- `coordinate-standard`: runs all phases unattended through the plugin's agents (Claude Code);
- `convert-standard`: phases 0–4 (0, 1, 2, 3a, 3b, 4a, 4b) and 6;
- `review-standard`: phase 5, independent review.

Requirements: macOS with Microsoft Word, Python 3.9+.

Install in Claude Code:

```
/plugin install struct-pdf-to-word --marketplace nhutruong-struct/struct-pdf-to-word
```

Installation, usage and contribution guide: <https://github.com/nhutruong-struct/struct-pdf-to-word>.
Workflow: [`skills/convert-standard/WORKFLOW.md`](skills/convert-standard/WORKFLOW.md) (common rules), with one file per phase in `skills/convert-standard/phases/` and the syntax, settings and lessons in `skills/convert-standard/reference/`.
