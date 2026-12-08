"""Write the data of a small synthetic work folder for the lanes test (tests/lanes/run.sh).

usage: make_fixture.py <work folder>

Every word is made up for the test: no text of any real standard.  The folder gets
standard.json, ex/src.txt, ex/eqs.txt, ex/tables.json, ex/rects.json and an empty ex/img/.
run.sh builds it with the plugin's own build.py and finalize.sh and uses the exported PDF as the
work folder's src.pdf, so the source is a real text-layer PDF with headings, numbered equations,
tables, running headers and page numbers, laid out over several pages.
"""
import json
import os
import sys

W = sys.argv[1]
os.makedirs(os.path.join(W, "ex", "img"), exist_ok=True)

CODE = "TCVN 0000:2026"
cfg = {
    "code": CODE,
    "file_stem": "TCVN 0000-2026",
    "header_title": "",
    "header_rule": True,
    "cover_title": "KHỐI THỬ – QUY TẮC TỔNG HỢP",
    "cover_subtitle": "",
    "cover_subtitle_place": "title",
    "cover_title_en": "Synthetic test blocks – Made-up rules",
    "cover_place_year": "HÀ NỘI – 2026",
    "cover_national_standard_en": "",
    "foreword": ["TCVN 0000:2026 is a synthetic document written only to test the lanes of the conversion workflow."],
    "foreword_in_toc": False,
    "toc_levels": 2,
    "t_tab_stops": [2.0, 7.0],
    "skip_pages": [],
    "first_body_page": 4,      # run.sh sets it from the exported PDF
    "page_offset": 0,
    "header_y": 60.0,
    "footer_y": 780.0,
    "glue_split": {},
    "max_lanes": 3,
    "no_space": [r"\(\d+\)P"],
    "table_fix": {},
    "merge_figs": {},
    "landscape_tables": [],
    "landscape_table_pt": None,
    "gate_accept": {},
}
json.dump(cfg, open(os.path.join(W, "standard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

WORDS = ("block", "edge", "load", "joint", "beam", "panel", "anchor", "plate", "strip", "frame")


def filler(clause, n):
    """n paragraphs of made-up prose, different enough for the token diff to align."""
    out = []
    for k in range(1, n + 1):
        a, b = WORDS[(clause * 3 + k) % 10], WORDS[(clause + 2 * k) % 10]
        out.append(f"Paragraph {k} of clause {clause} says that each test {a} next to a {b} keeps a gap of "
                   f"{clause},{k} mm and a mass of {10 * clause + k} kg, measured at {k + 2} points along "
                   f"the {b} before the {a} is accepted for the next step of the made-up procedure.")
    return out


src = [f"@TITLE TIÊU CHUẨN QUỐC GIA | {CODE} | Synthetic test blocks – Made-up rules",
       "# 1 Scope",
       *filler(1, 3),
       "**1.1** The rules of this clause apply to the test blocks listed in Bảng 1 and to the formulas below.",
       "(1)P Every test block is checked before it is used.",
       "## 1.2 Formulas",
       "The load on one test block is:",
       "@EQ p4_1",
       "where $q$ is the load per metre and $L$ is the length of the block.",
       "CAP Bảng 1 – Test blocks",
       "@TABLE p4t1",
       *filler(1, 4),
       "# 2 Terms",
       *filler(2, 5),
       "## 2.1 Second formula",
       "The made-up stiffness is:",
       "@EQ p5_1",
       *filler(2, 4),
       "# 3 Design",
       *filler(3, 4),
       "(2)P Every gap is measured twice.",
       "@EQ p6_1",
       "CAP Bảng 2 – Design values",
       "@TABLE p6t1",
       *filler(3, 3)]
open(os.path.join(W, "ex", "src.txt"), "w", encoding="utf-8").write("\n".join(src) + "\n")

eqs = ["p4_1 | (1) | F = q L",
       "p5_1 | (2) | k = \\frac{E A}{L}",
       "p6_1 | (3) | g = 2 a + 1"]
open(os.path.join(W, "ex", "eqs.txt"), "w", encoding="utf-8").write("\n".join(eqs) + "\n")


def table(tid, header, rows):
    cells = []
    for c, t in enumerate(header):
        cells.append({"r0": 0, "r1": 1, "c0": c, "c1": c + 1, "paras": [{"t": t, "a": "c", "b": True}]})
    for r, row in enumerate(rows, 1):
        for c, t in enumerate(row):
            cells.append({"r0": r, "r1": r + 1, "c0": c, "c1": c + 1, "paras": [{"t": t, "a": "c", "b": False}]})
    return {"id": tid, "widths": [60.0] * len(header), "nrows": len(rows) + 1, "cells": cells}


tables = {"p4t1": table("p4t1", ["Block", "Gap, mm", "Mass, kg"], [["A", "1,5", "12"], ["B", "2,0", "15"], ["C", "2,5", "18"]]),
          "p6t1": table("p6t1", ["Case", "Value 1", "Value 2"], [["1", "0,85", "1,10"], ["2", "0,90", "1,20"]])}
json.dump(tables, open(os.path.join(W, "ex", "tables.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({}, open(os.path.join(W, "ex", "rects.json"), "w"))
print(f"fixture data written to {W}")
