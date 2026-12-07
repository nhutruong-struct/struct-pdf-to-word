"""Phase gate: objective checks a coordinator (or the phase itself) runs before the next phase.

usage: venv/bin/python qa/gate.py <phase 0-5>
Uses out.docx (phase 1), out_f.docx + out.pdf (phases 2-4), REVIEW_REPORT.md (phase 5).
Every line is CHECK <name>: PASS | FAIL | MANUAL | ACCEPTED <detail>; the last line is GATE <n>: PASS | FAIL.
MANUAL items do not fail the gate but must be checked by eye and reported.
ACCEPTED = an exception listed with its reason in standard.json "gate_accept" (checked by eye before).
"""
import ast, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import stdcfg  # noqa: E402

CFG = stdcfg.load()
PY = sys.executable
results = []


def check(name, status, detail=""):
    results.append(status)
    print(f"CHECK {name}: {status} {detail}".rstrip())


def run(*args):
    p = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def path(name):
    return os.path.join(ROOT, name)


def need(name):
    if not os.path.exists(path(name)):
        check(f"file {name}", "FAIL", "missing")
        return False
    return True


def eqnums(pdf, first):
    import fitz
    out = []
    for i, p in enumerate(fitz.open(pdf)):
        if i + 1 < first:
            continue
        tabs = None  # table areas, found only on pages with a candidate
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).replace(" ", "").strip()
                m = re.fullmatch(r".*?\(((?:\d+|[A-Z]\.\d+))\)", t)
                if not (m and l["bbox"][0] > p.rect.width * 0.75):
                    continue
                if tabs is None:
                    tabs = [fitz.Rect(tb.bbox) for tb in p.find_tables().tables]
                # a "(400)" inside a table cell is cell content, not an equation number
                if any(r.contains(fitz.Rect(l["bbox"])) for r in tabs):
                    continue
                out.append(m.group(1))
    return out


def gate_structure(docx):
    if not need(docx):
        return
    rc, out = run("qa/structure.py", docx)
    accept = CFG.get("gate_accept", {}).get("structure", {})
    for kind in ("Clause numbers", "Captions"):
        m = re.search(kind + r": source (\d+), docx (\d+), differences (\d+)\n((?:  .*\n?)*)", out)
        if not m:
            check(f"structure {kind}", "FAIL", "no result: " + out.strip()[-300:])
            continue
        bad = []
        for l in m.group(4).splitlines():
            d = re.match(r"  \w+: source (\[.*?\]) \| docx (\[.*?\])", l)
            key = d and " -> ".join(", ".join(ast.literal_eval(x)) for x in d.groups())
            if key in accept:   # e.g. "1.1 -> 11.1"
                check(f"structure {kind} {key}", "ACCEPTED", accept[key])
            else:
                bad.append(l)
        ok = not bad and m.group(1) != "0"
        detail = f"source {m.group(1)}, docx {m.group(2)}, differences {len(bad)}"
        if bad:
            detail += "\n" + "\n".join(bad)[:1500]
        check(f"structure {kind}", "PASS" if ok else "FAIL", detail)


def gate_equations():
    if not (need("out.pdf") and need("ex/eqs.txt") and need("ex/src.txt")):
        return
    a = eqnums(path("src.pdf"), int(CFG["first_body_page"]))
    b = eqnums(path("out.pdf"), 1)
    ok = a == b
    detail = f"source {len(a)}, docx {len(b)}"
    if not ok:
        detail += f"; missing {[x for x in a if x not in b]}, extra {[x for x in b if x not in a]}"
    check("equation numbers", "PASS" if ok else "FAIL", detail)
    keys = {l.split("|")[0].strip() for l in open(path("ex/eqs.txt"), encoding="utf-8") if l.strip()}
    used = re.findall(r"^@EQ (\S+)", open(path("ex/src.txt"), encoding="utf-8").read(), re.M)
    miss = [k for k in used if k not in keys]
    check("@EQ keys in eqs.txt", "PASS" if not miss else "FAIL", f"{len(used)} used" + (f"; missing {miss}" if miss else ""))
    check("equation images", "MANUAL", "run qa/eqsheet.py out.pdf and compare every qa/eq*.png")


def gate_tables():
    if not need("out_f.docx"):
        return
    rc, out = run("qa/tabcmp.py", "out_f.docx")
    lines = [l for l in out.splitlines() if l.startswith(("OK", "DIFF"))]
    accept = CFG.get("gate_accept", {}).get("table numbers", {})
    bad = [l for l in lines if l.startswith("DIFF") and not re.search(r"\bsrc 0\b", l) and l.split()[1] not in accept]
    for l in lines:
        if l.startswith("DIFF") and l.split()[1] in accept:
            check(f"table {l.split()[1]}", "ACCEPTED", accept[l.split()[1]])
    manual = [l.split()[1] for l in lines if re.search(r"\bsrc 0\b", l)]
    ok_n = sum(l.startswith("OK") for l in lines)
    check("table numbers", "PASS" if not bad and lines else "FAIL",
          f"{ok_n} OK" + ("\n" + "\n".join(bad)[:1500] if bad else ""))
    if manual:
        check("hand-typed tables (@GRID)", "MANUAL", "compare cell by cell: " + ", ".join(manual))
    check("empty cells and dashes", "MANUAL", "empty cells of the source stay empty in every table")


def gate_text():
    if not need("out_f.docx"):
        return
    rc, out = run("qa/spacing.py", "out_f.docx")
    m = re.search(r"glued: (\d+)", out)
    if not m:
        check("spacing", "FAIL", out.strip()[-300:])
    else:
        accept = CFG.get("gate_accept", {}).get("spacing", {})
        bad = []
        for l in out.splitlines():
            t = re.match(r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")\s+= """, l)
            if not t:
                continue
            tok = ast.literal_eval(t.group(1))
            if tok in accept:
                check(f"spacing {tok}", "ACCEPTED", accept[tok])
            else:
                bad.append(l)
        check("spacing", "PASS" if not bad else "FAIL",
              f"glued: {len(bad)}" + ("\n" + "\n".join(bad)[:1500] if bad else ""))
    rc, out = run("qa/textdiff.py", "out_f.docx")
    n = len([l for l in out.splitlines() if l.startswith("REVIEW")])
    m = re.search(r"groups .*", out)
    check("textdiff REVIEW lines", "MANUAL", f"{n} lines, each needs a conclusion in HANDOFF.md ({m.group(0) if m else ''})")


def gate_page_geometry():
    """page_offset, header_y, footer_y in standard.json must match the page numbers and running header of src.pdf."""
    import fitz
    doc = fitz.open(path("src.pdf"))
    off, hy, fy = int(CFG["page_offset"]), float(CFG["header_y"]), float(CFG["footer_y"])
    offs, num_y0, head_y1 = {}, [], []
    for i in range(int(CFG["first_body_page"]) - 1, doc.page_count):
        p = doc[i]
        if p.rect.width > p.rect.height:
            continue  # header_y/footer_y are portrait coordinates; landscape pages are not filtered by them
        foot = None  # the page number is the lowest number-only line at the page foot
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                y0, y1 = l["bbox"][1], l["bbox"][3]
                if re.fullmatch(r"\d{1,4}", t) and y0 > p.rect.height * 0.85:
                    if foot is None or y0 > foot[1]:
                        foot = (int(t), y0)
                elif CFG["code"] in t and y1 < p.rect.height * 0.12:
                    head_y1.append(y1)
        if foot:
            offs[foot[0] - (i + 1)] = offs.get(foot[0] - (i + 1), 0) + 1
            num_y0.append((foot[0] - (i + 1), foot[1]))
    if not offs:
        check("page_offset", "MANUAL", "no page numbers found at the page foot: check printed numbers by eye")
    else:
        best = max(offs, key=offs.get)
        check("page_offset", "PASS" if best == off else "FAIL",
              f"standard.json {off}, page numbers say {best} ({offs[best]} of {sum(offs.values())} pages)")
        ys = [y for o, y in num_y0 if o == best]  # only feet that are real page numbers
        check("footer_y", "PASS" if min(ys) > fy else "FAIL",
              f"standard.json {fy}, page numbers start at y {min(ys):.1f}")
    if head_y1:
        check("header_y", "PASS" if max(head_y1) < hy else "FAIL",
              f"standard.json {hy}, running header ends at y {max(head_y1):.1f}")
    else:
        check("header_y", "MANUAL", f"no running header with {CFG['code']!r} found: check by eye")


def stale():
    newest = max(os.path.getmtime(path(f)) for f in ("ex/src.txt", "ex/eqs.txt", "standard.json") if os.path.exists(path(f)))
    for f in ("out_f.docx", "out.pdf"):
        if os.path.exists(path(f)) and os.path.getmtime(path(f)) < newest:
            check(f"{f} up to date", "FAIL", "older than ex/ or standard.json: rebuild and finalize")


phase = int(sys.argv[1])
if phase == 0:
    need("src.pdf")
    placeholders = [k for k in ("code", "file_stem", "cover_title", "cover_place_year")
                    if not CFG.get(k) or "xxxx" in str(CFG.get(k)) or "yyyy" in str(CFG.get(k))]
    check("standard.json filled", "PASS" if not placeholders else "FAIL", ", ".join(placeholders))
    check("foreword", "PASS" if CFG["foreword"] else "MANUAL", f"{len(CFG['foreword'])} paragraphs (copied verbatim?)")
    try:
        import fitz, docx, latex2mathml, lxml  # noqa: F401
        check("python packages", "PASS")
    except ImportError as e:
        check("python packages", "FAIL", str(e))
    xsl = "/Applications/Microsoft Word.app/Contents/Resources/mathml2omml.xsl"
    check("Microsoft Word", "PASS" if os.path.exists(xsl) else "FAIL", "" if os.path.exists(xsl) else xsl)
    if os.path.exists(path("src.pdf")):
        gate_page_geometry()
elif phase == 1:
    gate_structure("out.docx")
elif phase == 2:
    stale(); gate_structure("out_f.docx"); gate_equations()
elif phase == 3:
    stale(); gate_structure("out_f.docx"); gate_equations(); gate_tables()
elif phase == 4:
    stale(); gate_structure("out_f.docx"); gate_equations(); gate_tables(); gate_text()
    check("layout", "MANUAL", "side-by-side pages: borders, equation numbers, figures, blank pages")
elif phase == 5:
    if need("REVIEW_REPORT.md"):
        s = open(path("REVIEW_REPORT.md"), encoding="utf-8").read()
        heads = [h for h in ("## (a)", "## (b)", "## (c)") if h not in s]
        check("report sections", "PASS" if not heads else "FAIL", ("missing " + ", ".join(heads)) if heads else "")
        part = re.split(r"^## ", s, flags=re.M)
        a = next((p for p in part if p.startswith("(a)")), "")
        rows = [l for l in a.splitlines() if re.match(r"\|\s*\d+\s*\|", l)]
        check("(a) content deviations", "PASS" if not rows else "FAIL", f"{len(rows)} rows")
else:
    sys.exit("phase must be 0-5")
print(f"GATE {phase}: {'FAIL' if 'FAIL' in results else 'PASS'}")
