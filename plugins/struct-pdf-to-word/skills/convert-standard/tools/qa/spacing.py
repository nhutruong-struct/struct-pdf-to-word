"""Missing-space check: words in the docx that are two adjacent source words glued together.

usage: spacing.py out.docx      (path relative to the work folder or absolute)
Source = src.pdf words (pages after the cover, header/footer dropped); docx = every paragraph
(body and tables), text of w:t and m:t in document order.  A docx token that is not a source
token but equals source token i + token i+1 is reported with its source context.

Not reported, because no space is missing there:
- the join falls on an edge inside a Word equation: base | subscript or superscript,
  numerator | denominator, a script followed by more math; the outer edges of an equation
  still count, so "$S′$đến" is reported;
- in text runs, the join falls where a subscript or superscript starts (n_x written as "n" +
  subscript "x" reads "nx"), or where a script ends and an operator or digit follows ("h_0/2");
  a letter after a script is still reported (it may be a lost space: "σ_skhi");
- source token i ends with a hyphen at the end of its line and token i+1 starts the next line
  ("4301-" / "1:1986": a line break, not a space, separates them).
"""
import os, re, sys, unicodedata, zipfile
import fitz
from lxml import etree

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import stdcfg
CFG = stdcfg.load()
FIRST_PAGE = int(os.environ.get("FIRST_PAGE", CFG["first_body_page"]))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
# equation parts whose edges are notation, not missing spaces
MATH_PARTS = {M + t for t in ("e", "sub", "sup", "num", "den", "deg", "lim", "fName")}
HYPHENS = "-‐‑–"


def nfc(t):
    return unicodedata.normalize("NFC", t)


src = fitz.open(os.path.join(S, "src.pdf"))
words = []   # (text, (page, block, line))
for i, p in enumerate(src):
    if i + 1 < FIRST_PAGE:
        continue
    for w in p.get_text("words"):
        if w[3] < CFG["header_y"] or w[1] > CFG["footer_y"]:   # header / footer
            continue
        words.append((nfc(w[4]), (i, w[5], w[6])))
have = {t for t, _ in words}
glued = {}   # glued token -> {len(a): (a, b)}
for (a, la), (b, lb) in zip(words, words[1:]):
    if not (re.search(r"\w", a) and re.search(r"\w", b)):
        continue
    if a[-1] in HYPHENS and la != lb:   # hyphen at a line break
        continue
    glued.setdefault(a + b, {}).setdefault(len(a), (a, b))


def run_align(r):
    v = r.find(f"{W}rPr/{W}vertAlign")
    return v.get(W + "val", "baseline") if v is not None else "baseline"


def para_text(par):
    """Text of a paragraph (NFC) and the offsets that are notation edges, not missing spaces."""
    parts, edges = [], set()
    n = 0
    prev = "baseline"   # vertAlign of the last text run outside equations

    def add(t):
        nonlocal n
        t = nfc(t)
        parts.append(t)
        n += len(t)

    def walk(el, in_math):
        nonlocal prev
        for ch in el:
            if ch.tag in (W + "t", M + "t"):
                add(ch.text or "")
            elif ch.tag in (W + "tab", W + "br", W + "cr"):
                add(" ")
            elif ch.tag == W + "r" and not in_math:
                text = "".join(t.text or "" for t in ch.iter(W + "t"))
                if text:
                    cur = run_align(ch)
                    if cur != prev and cur != "baseline":
                        edges.add(n)   # base | subscript or superscript: n_x, x_M, p_1
                    elif cur != prev and not text[0].isalpha():
                        edges.add(n)   # script | operator or digit: h_0/2 (a letter may be a lost space)
                    prev = cur
                walk(ch, in_math)
            elif ch.tag == M + "oMath":
                start = n
                walk(ch, True)
                edges.discard(start)   # outer edges of an equation are real joins
                edges.discard(n)
                prev = "baseline"
            elif in_math and ch.tag in MATH_PARTS:
                edges.add(n)
                walk(ch, True)
                edges.add(n)
            elif ch.tag != W + "p":   # nested paragraphs are read on their own
                walk(ch, in_math)

    walk(par, False)
    return "".join(parts), edges


x = etree.fromstring(zipfile.ZipFile(os.path.join(S, sys.argv[1])).read("word/document.xml"))
found = {}
for par in x.iter(W + "p"):
    txt, edges = para_text(par)
    for m in re.finditer(r"\S+", txt):
        tok = m.group()
        if tok in have or tok not in glued or re.fullmatch(r"[\d,.]+", tok):   # skip TOC page numbers
            continue
        real = [k for k in glued[tok] if m.start() + k not in edges]
        if real:
            found.setdefault(tok, (glued[tok][real[0]], txt.strip()[:110]))
for tok, ((a, b), ctx) in sorted(found.items()):
    print(f"{tok!r:28} = {a!r} + {b!r}   | {ctx}")
print("glued:", len(found))
