# `ex/src.txt` syntax

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.

| Line starts with | Meaning |
|---|---|
| `@TITLE a \| b \| c` | Title lines at the top of the document |
| `# 8 Name`, `## 8.7 Name`, `### 8.7.1 Name` | Level 1/2/3 headings (go into the TOC) |
| `#A Phụ lục A \| (tham khảo) \| Name` | Appendix heading |
| `**8.7.2** Text…` | Unnamed clause (bold number at the start of the paragraph) |
| (plain text) | Paragraph |
| `> …`, `>> …`, `>>> …` | Indented paragraph, level 1/2/3 (symbol explanations, lists) |
| `@C …` / `@R …` | Centered / right-aligned paragraph |
| `@T a\tb\tc` | Line with tabs |
| `CAP Bảng 6 – …` / `CAP Hình F.2 – …` | Table/figure caption. "(tiếp theo)" or "(kết thúc)" joins it onto the previous table |
| `NOTE …` | Small-print note |
| `LEGH CHÚ DẪN:` / `LEG 1 – …` | Figure legend |
| `SYM $F$ Tải trọng` | One line of the list of symbols |
| `TERM 3.1.1` + `TERMNAME **Name** (english), $X$` | Term |
| `@EQ key` | Equation, LaTeX taken from `eqs.txt`. Options after the key: `left` or `left=<cm>` (flush left with that indent, default 1.0 cm, for an unnumbered formula the source does not centre), `pt=<size>` (smaller font for a formula wider than the line; the number keeps the body size), e.g. `@EQ p71_1 left`, `@EQ p111_2 pt=10.5` |
| `@MATH (number) LaTeX` | Display equation typed inline. Options in brackets: `@MATH[left=0.5,pt=10.5] (n) LaTeX` |
| `@FIG key` | Figure cropped from the PDF. `@FIG key scale=0.9` shrinks it, e.g. so that it fits under the text above instead of leaving half a page empty |
| `@NEWPAGE` | The next paragraph, heading or table starts a new page (for example the bibliography, where the source starts a new page) |
| `@TABLE key` | Table taken from `tables.json` |
| `@GRID 1.6,1,1 H=1` … `@ENDGRID` | Hand-typed table |
| `@RULE …`, `@SKIP …` | Ignored |

The Vietnamese keywords (`Bảng`, `Hình`, `Phụ lục`, `CHÚ DẪN`, `tiếp theo`, `kết thúc`) are matched by the scripts as they appear in Vietnamese standards. Keep them exactly as in the source.

Inside a line:
- `**bold**`, `*italic*`;
- `\*` is a literal asterisk, e.g. `СНиП 2.01.07-85\*`;
- `$W_{k}$`, `$h^{2}$`, `$\bar{α}$` are math symbols. Greek letters can be written directly or as `\gamma`.

`@GRID` tables:
- The numbers after `@GRID` are the relative column widths.
- `H=n` is the number of header rows.
- One row per line, cells separated by ` | `.
- A `<` cell merges with the cell to its left; a `^` cell merges with the cell above.
- A cell starting with `L:` is left-aligned.
- An empty cell stays empty: nothing between the two `|`.

```
@GRID 1.6,1,1,1,1,1 H=1
**Dạng địa hình** | $c_{r}$ | $ℓ$, m | $\bar{ε}$ | $\bar{b}$ | $\bar{α}$
A | 0,15 | 198,12 | 1/8 | 0,80 | 1/9
@ENDGRID
```
