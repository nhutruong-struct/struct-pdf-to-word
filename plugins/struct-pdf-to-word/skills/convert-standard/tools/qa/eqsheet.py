import os
import fitz, re, sys, json
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
src = fitz.open(S + 'src.pdf'); out = fitz.open(os.path.join(S, sys.argv[1]))
R = json.load(open(S + 'ex/rects.json'))
eqs = [l.split('|') for l in open(S + 'ex/eqs.txt') if l.strip()]
pairs = []
for name, num, tex in eqs:
    name, num = name.strip(), num.strip()
    pno, *r = R[name]
    a = src[pno - 1].get_pixmap(dpi=130, clip=fitz.Rect(r) + (-2, -4, 2, 4))
    b = None
    for p in out:
        if num:
            hits = []
            for blk in p.get_text('dict')['blocks']:
                for ln in blk.get('lines', []):
                    tx = ''.join(sp['text'] for sp in ln['spans']).replace(' ', '')
                    if tx.endswith(num) and ln['bbox'][2] > 500:
                        hits.append(fitz.Rect(ln['bbox']))
        else:
            hits = p.search_for('15,4')
        if hits:
            h = hits[0]
            b = p.get_pixmap(dpi=130, clip=fitz.Rect(40, h.y0 - 30, 560, h.y1 + 30)); break
    pairs.append((name + ' ' + num, a, b))
per = 5
for g in range(0, len(pairs), per):
    grp = pairs[g:g + per]
    W = max(max(a.width, b.width if b else 0) for _, a, b in grp)
    H = sum(a.height + (b.height if b else 20) + 30 for _, a, b in grp)
    o = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, W, H), False); o.clear_with(255)
    y = 0
    for lab, a, b in grp:
        a.set_origin(0, y); o.copy(a, a.irect); y += a.height + 4
        if b:
            b.set_origin(0, y); o.copy(b, b.irect); y += b.height
        y += 26
        # separator
        for x in range(W):
            pass
    o.save(S + f'qa/eq{g // per:02d}.png')
print(len(pairs))
