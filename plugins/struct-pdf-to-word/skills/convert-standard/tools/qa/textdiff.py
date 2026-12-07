"""Token-level diff: source PDF prose (minus equations, figures, tables, headers) vs output docx prose."""
import os
import fitz, json, re, sys, difflib, unicodedata
import docx
from docx.oxml.ns import qn
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import stdcfg
CFG = stdcfg.load()
OUT = sys.argv[1]
R = json.load(open(S + 'ex/rects.json'))
src = fitz.open(S + 'src.pdf')
TOK = re.compile(r"\d+(?:,\d+)*|[A-Za-zÀ-ỹđĐ]+")

def toks(t):
    t = unicodedata.normalize('NFC', t)
    return [w.lower() for w in TOK.findall(t) if not (len(w) == 1 and w.isalpha()) and not re.search("[\u0370-\u03ff]", w)]

# ---- source
excl = {}
for name, (pno, x0, y0, x1, y1) in R.items():
    excl.setdefault(pno, []).append(fitz.Rect(x0, y0, x1, y1))
stoks, sloc = [], []
for i, p in enumerate(src):
    pno = i + 1
    if pno < CFG["first_body_page"]:
        continue
    rects = list(excl.get(pno, []))
    try:
        for tb in p.find_tables().tables:
            rects.append(fitz.Rect(tb.bbox))
    except Exception:
        pass
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            bb = fitz.Rect(l['bbox'])
            if bb.y1 < CFG["header_y"] or bb.y0 > CFG["footer_y"]:   # header / footer
                continue
            if any(r.intersects(bb) and (r & bb).get_area() > 0.5 * bb.get_area() for r in rects):
                continue
            # drop math-font spans (Symbol / MT Extra / Cambria Math)
            s = ''.join(sp['text'] for sp in l['spans'] if not re.search('Symbol|MT Extra|Math', sp['font']))
            for w in toks(s):
                stoks.append(w); sloc.append(pno)

# ---- output (docx body, skip until first Heading 1)
d = docx.Document(os.path.join(S, OUT))
body = d.element.body
otoks, oloc = [], []
started = False
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for el in body.iterchildren():
    if el.tag == W + 'p':
        sty = el.find(f'{W}pPr/{W}pStyle')
        if sty is not None and sty.get(W + 'val') in ('Heading1', '1'):
            started = True
        if not started:
            # @TITLE block precedes first heading; include it too
            pass
        if el.find('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMathPara') is not None:
            continue
        txt = ''.join(t.text or '' for t in el.iter(W + 't'))
        if started:
            for w in toks(txt):
                otoks.append(w); oloc.append(txt[:60])
json.dump({'s': stoks, 'sl': sloc, 'o': otoks, 'ol': oloc}, open(S + 'qa/toks.json', 'w'), ensure_ascii=False)
print(len(stoks), len(otoks))
sm = difflib.SequenceMatcher(None, stoks, otoks, autojunk=False)
# Group hunks closer than GAP tokens; a group whose letters are the same multiset on both sides
# is reordering noise (subscripts read in another order, symbol glued to the next word): counted, not shown.
# EVERY group printed under REVIEW must be checked by hand against the PDF -- do not dismiss by pattern.
from collections import Counter
GAP = 3
ops = [op for op in sm.get_opcodes()]
groups, cur = [], None
for k, (tag, a0, a1, b0, b1) in enumerate(ops):
    if tag == 'equal':
        if cur and a1 - a0 > GAP:
            groups.append(cur); cur = None
        continue
    cur = [a0, a1, b0, b1] if cur is None else [cur[0], a1, cur[2], b1]
if cur:
    groups.append(cur)
noise = symbols = 0
review = []
WORDS = {'cho', 'khi', 'xem', 'hai', 'ba', 'hay', 'sau', 'ra', 'min', 'max', 'tin', 'bao', 'nay', 'nhà', 'mái'}
for a0, a1, b0, b1 in groups:
    if Counter(''.join(stoks[a0:a1])) == Counter(''.join(otoks[b0:b1])):
        noise += 1
        continue
    # math symbols read as letters (c_x -> 'cx', z_e -> 'ze', Cyrillic т for m): short ASCII tokens only
    side = stoks[a0:a1] + otoks[b0:b1]
    if side and all(re.fullmatch(r"[a-zтε]{1,3}", w) and w not in WORDS for w in side):
        symbols += 1
        continue
    review.append((a0, a1, b0, b1))
for a0, a1, b0, b1 in review:
    ctx = ' '.join(stoks[max(0, a0 - 4):a0])
    print(f"REVIEW p{sloc[min(a0, len(sloc)-1)]} ...{ctx} | SRC: {' '.join(stoks[a0:a1])[:200]} | OUT: {' '.join(otoks[b0:b1])[:200]}")
print(f'groups {len(groups)}: reorder-noise {noise}, symbol-only {symbols}, to review {len(review)}')
