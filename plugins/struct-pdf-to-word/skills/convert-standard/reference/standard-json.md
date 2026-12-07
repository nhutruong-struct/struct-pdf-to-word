# `standard.json`

Part of the struct-pdf-to-word workflow. Read [`../WORKFLOW.md`](../WORKFLOW.md) sections 1–3 first.

| Key | Meaning | Example (TCVN 2737:2023) |
|---|---|---|
| `code` | Document number, used in the header and on the cover | `"TCVN 2737:2023"` |
| `file_stem` | File name when filed | `"TCVN 2737-2023"` |
| `header_title` | Title in the header | `"Tải trọng và tác động"` |
| `cover_title`, `cover_subtitle`, `cover_title_en` | Title lines on the cover | `"TẢI TRỌNG VÀ TÁC ĐỘNG"`, `"TIÊU CHUẨN THIẾT KẾ"`, `"Loads and Actions – Design standard"` |
| `cover_place_year` | Last line of the cover | `"HÀ NỘI – 2023"` |
| `cover_national_standard_en` | Small line under the colour band (`""` if unused) | `"NATIONAL STANDARD"` |
| `foreword` | Foreword paragraphs, **copied verbatim** | |
| `skip_pages` | Pages left out of the draft | `[2, 3, 4, 5]` |
| `first_body_page` | First page of body content, used by the check scripts | `6` |
| `page_offset` | Printed page number = PDF page + `page_offset`. Decides inner/outer margins during extraction | `1` (TCVN 5574:2018: `2`) |
| `header_y`, `footer_y` | Text above `header_y` (header) or below `footer_y` (page number) is ignored; pt coordinates on a portrait page | `50`, `788` (TCVN 5574:2018: `60`, `782`) |
| `glue_split` | Glued words specific to this standard | `{"giátrị": "giá trị"}` |
| `table_fix` | Fixes for misread table cells | |
| `merge_figs` | Figures to merge from several pieces, by caption prefix: `{"Hình D.1": null, "Hình F.5a": "Mặt bằng"}`. The value is `null`, or the text of a label printed above the first piece where the picture must start. Sub-captions between the pieces go into the picture; legends (`LEGH`/`LEG`) and notes below stay text | |
| `landscape_tables` | Tables the source prints on landscape pages, by caption prefix. A list item groups consecutive tables into one landscape section; each table takes its continuation captions, unit line and notes with it. The caption prefix matches whole numbers only ("Bảng 1" does not match "Bảng 10") | `["Bảng 10", ["Bảng 6", "Bảng 7"]]` (TCVN 5574:2018) |
| `landscape_table_pt` | Font size of the landscape tables (`null`: the normal table size) | `9` (TCVN 5574:2018, 24 columns) |
| `gate_accept` | `qa/gate.py` exceptions checked by eye, with reasons: `{"table numbers": {"4": "reason"}, "spacing": {"Rbtb": "reason"}, "charset": {"Δt": "reason"}, "structure": {"1.1 -> 11.1": "reason"}}` (a `spacing` or `charset` key is the token as `spacing.py` / `charset.py` prints it; a `structure` key is "source -> docx" of one `structure.py` difference, for a heading number the user approved correcting) | Tables 4, F.10 |

To change the font, size or margins, edit `FONT`, `BODY`, `TABLE_PT`, `M_L…` (landscape pages: `LM_L…`) at the top of `scripts/build.py`.
