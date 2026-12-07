"""Missing-space check: words in the docx that are two adjacent source words glued together.

usage: spacing.py out.docx      (path relative to the work folder or absolute)
Source = src.pdf words (pages after the cover, header/footer dropped); docx = every paragraph
(body and tables), text of w:t and m:t in document order.  A docx token that is not a source
token but equals source token i + token i+1 is reported with its source context.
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


def nfc(t):
    return unicodedata.normalize("NFC", t)


src = fitz.open(os.path.join(S, "src.pdf"))
stoks = []
for i, p in enumerate(src):
    if i + 1 < FIRST_PAGE:
        continue
    for w in p.get_text("words"):
        if w[3] < CFG["header_y"] or w[1] > CFG["footer_y"]:   # header / footer
            continue
        stoks.append(nfc(w[4]))
have = set(stoks)
glued = {}
for a, b in zip(stoks, stoks[1:]):
    if re.search(r"\w", a) and re.search(r"\w", b):
        glued.setdefault(a + b, (a, b))

x = etree.fromstring(zipfile.ZipFile(os.path.join(S, sys.argv[1])).read("word/document.xml"))
found = {}
for par in x.iter(W + "p"):
    txt = nfc("".join((t.text or "") if t.tag.endswith("}t") else " " for t in par.iter(W + "t", M + "t", W + "tab", W + "br", W + "cr")))
    for tok in txt.split():
        if tok not in have and tok in glued and not re.fullmatch(r"[\d,.]+", tok):   # skip TOC page numbers
            found.setdefault(tok, txt.strip()[:110])
for tok, ctx in sorted(found.items()):
    a, b = glued[tok]
    print(f"{tok!r:28} = {a!r} + {b!r}   | {ctx}")
print("glued:", len(found))
