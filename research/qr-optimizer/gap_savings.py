"""Sharp possible savings when byte count minus scalar count is small."""
from collections import defaultdict, deque
from pathlib import Path
from subprocess import run

from cuts import proofs
from earliest import lead
from earliest_dp import END, START, INF, copy, graph
from emit import render
import multi_lead
from optimize import HEADER, offers, solve
from paired import SAVINGS, can_improve, declared
from transfer_floor import window

OUT = Path('out/gap-savings')
TMP = Path('.tmp/gap-savings')
CAP = 44
EXPECTED = (
    (-291,-251,-211,-171,-132,-94,-56,-18,20,58,82,111,135,164,188),
    (-316,-274,-232,-190,-148,-106,-64,-22,20,62,88,120,146,178,204),
    (-344,-300,-256,-212,-168,-124,-80,-36,8,52,80,114,142,176,204))


def intervals(b,cap=CAP,other=None,scale=1,penalty=1,*,parity=False):
    """Maximize scale times copy bits less penalty times paired bits.

    With parity enabled split states by the low bit of the price difference.
    The queue at level k exhausts all words of one byte before k advances.
    """
    if other is None:
        other = b
    first,edges,tail = graph(b,cap,'difference')
    assert first==1
    x,r = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),other)
    y = 25+HEADER[13][b]
    row = defaultdict(dict)
    row[1][START,r,(x-y)%2 if parity else 0] = scale*x-penalty*y,'”',bytes.fromhex('a1b1'),y
    ends = {}
    for k in range(1,cap+1):
        todo = deque(row[k])
        while todo:
            v,r,d = todo.popleft()
            diff,text,raw,bits = row[k][v,r,d]
            a,h,p,q = v
            for z,u,c,w in edges.get(v,()):
                assert z==len(w)-1
                if k+z+tail[u]>cap:
                    continue
                e,m = u[:2]
                dy = 12*(e!=a)+HEADER[m][b]*((e,m)!=(a,h))+(8*len(w) if m==4 else 13)
                dx,r2 = copy(r,c,w,other)
                key = u,r2,(d+dx-dy)%2 if parity else 0
                score = diff+scale*dx-penalty*dy
                if score>row[k+z].get(key,(-INF,))[0]:
                    row[k+z][key] = score,text+c,raw+w,bits+dy
                    if not z:
                        todo.append(key)
        for (v,r,d),path in row[k].items():
            if v==END:
                tag = (k,d) if parity else k
                ends[tag] = max(path,ends.get(tag,(-INF,)))
        row[k].clear()
    return ends


def one(b):
    # The final 亥 can only have declared copies on 29.
    endings = [(e,m) for e,m in offers('亥',True)[bytes.fromhex('baa5')] if e>0]
    assert sorted(endings)==[(29,4),(29,13)]
    ends = intervals(b)
    assert list(ends)==list(range(30,CAP+1))
    for k,(delta,text,raw,y) in ends.items():
        assert delta==EXPECTED[b][k-30]
        whole = max([delta+12]+[ends[h][0]+24 for h in range(30,k)])
        assert whole==delta+12 and (whole>0)==(k>=38)
        print('Width',b,'gap',k,'interval',delta,'whole upper',whole,flush=True)
        if k<38:
            continue
        assert whole==SAVINGS[b][k-38]
        text = 'Ą'+text
        raw = b'\xc0'+raw
        assert len(raw)-len(text)==k
        old = solve(text,raw,b)
        fresh = declared(text,raw,b)
        assert fresh.bits==y+HEADER[4][b]+8
        assert old.bits-fresh.bits==whole
        assert can_improve(text,raw,b,old,fresh.bits)
        assert not can_improve(text,raw,b,old,fresh.bits-1)
        assert tuple(proofs(text,raw))[b]['bits']==old.bits
        assert window((text,raw))[0][0,0][b]==fresh.bits
        lead(text,fresh)
        v = (9,15,27)[b]
        for name,plan in (('previous',old),('paired',fresh)):
            image = render(text,raw,'L',v,plan.segments)
            dest = OUT/f'gap{k}-v{v}-{name}'
            dest.with_suffix('.png').write_bytes(image)
            dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments))
        print('  Matched at',len(text),len(raw),old.bits,fresh.bits,'both readers',flush=True)


def multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    old = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = old
    binary = TMP/'difference'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    f,r = 13,30
    assert f+r+1==CAP
    run([binary,str(f),str(r),'difference',TMP],check=True)
    print('Multiple lead requires gap at least',CAP+1,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    for j in range(3):
        one(j)
    multiple()
