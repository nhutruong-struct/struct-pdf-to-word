import os
import re,json,sys,fitz
EX=os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/ex'
R=json.load(open(EX+'/rects.json'))
doc=fitz.open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/src.pdf')
L=open(EX+'/src.txt').read().split('\n')
# caption key -> (first line index offset rule): merge all group lines from first FIG (or given start word) up to stop
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import stdcfg
CFG = stdcfg.load()
# {caption prefix: option}; option None | 'Mặt bằng' (start at that word) | '@STOPNOTE'
JOBS=CFG['merge_figs']
def find_y(page, text, after):
    best=None
    for b in page.search_for(text):
        if b.y0>after and (best is None or b.y0<best.y0): best=b
    return best
out=list(L)
for key,opt in JOBS.items():
    ci=[i for i,l in enumerate(out) if l.startswith('CAP **'+key)]
    assert len(ci)==1,(key,ci)
    i=ci[0]; j=i
    while j>0 and re.match(r'(@FIG|@C|> \*\*|NOTE|CHÚ DẪN|\d+ – |@T )',out[j-1]): j-=1
    grp=out[j:i]
    figs=[g.split()[1] for g in grp if g.startswith('@FIG')]
    pno=R[figs[0]][0]; page=doc[pno-1]
    y0=min(R[f][2] for f in figs)
    if opt=='Mặt bằng':
        y0=find_y(page,'Mặt bằng',y0-80).y0-3; start=j
    else:
        start=j+[k for k,g in enumerate(grp) if g.startswith('@FIG')][0]
    # stop at first CHÚ DẪN / NOTE after the first fig (keep those as text)
    stop=i
    for k in range(start,i):
        if out[k].startswith(('CHÚ DẪN','NOTE')) and (opt!='@STOPNOTE' or True):
            stop=k; break
    if stop<i:
        word='CHÚ DẪN' if out[stop].startswith('CHÚ DẪN') else 'CHÚ THÍCH'
        yb=find_y(page,word,y0).y0-2
    else:
        yb=find_y(page,key.strip(),y0).y0-2
    lastfig=max(R[f][4] for f in figs if out.index('@FIG '+f if False else [g for g in out if g.startswith('@FIG '+f)][0])<stop)
    y1=max(yb, 0)
    rect=fitz.Rect(40,y0-1,557,y1)
    name=f'm{pno}_{key.split()[1].strip("–")}'
    page.get_pixmap(dpi=300,clip=rect).save(f'{EX}/img/{name}.png')
    print(key,pno,[round(v) for v in rect],out[start][:20],'..',out[stop-1][:30])
    out[start:stop]=[f'@FIG {name}']
open(EX+'/src.txt','w').write('\n'.join(out))
