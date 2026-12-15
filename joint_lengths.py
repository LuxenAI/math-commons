"""Independent replay and renderable optima at simultaneous lengths."""
from itertools import groupby
from pathlib import Path
from subprocess import run

from earliest import lead
from emit import render, stream
from length_bound import BASE, floor_bits, recipe
from length_price import seed
import multi_lead
from optimize import HEADER, Plan, band_of, capacity
from paired import js_options
from spread import frontier

OUT = Path('out/joint-lengths')
TMP = Path('.tmp/joint-lengths')
LIMITS = ((3100,3694),(3490,4096),(3710,4344))


def alternative(t):
    """39 or 40 scalars, 38 native cells, one or two Byte words."""
    assert t in (6,7)
    text = '”±÷≤●∵◆↑∧＿腑葉靴悒鲣唾阽ﾚ'+'釟'*(t-5)+'睿哉跆最離鞣外棍幔腥瑾沃怪墅邯漯崖豈比亥'
    labels = (
        [(15,13)]+[(30,13)]*5+[(28,13),(30,13),(28,13),(25,8),(28,13),
        (25,8),(28,13),(25,8),(30,13),(28,13),(20,13)]+[(20,4)]*(t-5)+
        [(30,8),(30,13),(25,8),(30,13),(30,13),(25,8),(30,8),(30,13),
        (28,13),(30,13),(30,13),(30,13),(30,13),(28,13),(30,13),(28,13),
        (30,13),(30,13),(26,8),(26,8),(26,13)])
    segments = []
    for (e,h),words in groupby(zip(labels,text,strict=True),key=lambda w:w[0]):
        data = bytearray()
        for _,c in words:
            byte,native = js_options(c)
            data.extend(byte[e] if h==4 else dict(native)[h])
        segments.append((e,h,bytes(data)))
    raw = b''.join(w for e,h,w in segments)
    plan = Plan(BASE[1]+126+16*(t-6),tuple(segments))
    lead(text,plan)
    return text,raw,plan.segments


def build(m,n,j):
    r = recipe(m,n,j)
    if r is None:
        raise ValueError('Impossible lengths')
    if r.special:
        return alternative(m-33)
    text,_,source = seed()
    pieces = list(source)
    x,y,z = r.copies,r.utf8,r.digits
    if x:
        words = bytes.fromhex('e1a1')*x
        assert pieces[4]==(20,4,b'\xa1')
        if 16*x<=HEADER[8][j]+13*x:
            pieces[4] = (20,4,b'\xa1'+words)
        else:
            pieces.insert(5,(20,8,words))
        text = text[:7]+'癸'*x+text[7:]
    lead(text,Plan(BASE[j]+min(16*x,HEADER[8][j]+13*x),tuple(pieces)))
    if y:
        # Allocate up to three extra bytes per scalar in a single UTF-8 segment.
        a,b = divmod(n-m-30-x,3)
        tail = '𠀀'*a+('','π','漢')[b]+'0'*(y-a-bool(b))
        assert len(tail)==y
        pieces.append((26,4,tail.encode()))
        text+=tail
    if z:
        pieces.append((26,1,b'0'*z))
        text+='0'*z
    raw = b''.join(w for e,h,w in pieces)
    assert (len(text),len(raw))==(m,n)
    return text,raw,tuple(pieces)


def scan(m,n,v,level='L'):
    j = band_of(v)
    price = floor_bits(m,n,j)
    text,raw,segments = build(m,n,j)
    assert (len(text),len(raw))==(m,n)
    assert price==len(stream(v,segments))<=capacity(v,level)
    data = render(text,raw,level,v,segments)
    name = OUT/f'{m}-{n}-{v}-{level}'
    name.with_suffix('.png').write_bytes(data)
    name.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
        f'{e} {h} {w.hex()}\n' for e,h,w in segments))
    print(v,level,m,n,recipe(m,n,j),'both readers',flush=True)


def examples():
    OUT.mkdir(exist_ok=True,parents=True)
    for v in (9,10,27):
        for m,n in ((39,77),(40,79),(42,81),(41,77),(49,90),(50,81)):
            scan(m,n,v)
    scan(37,71,10,'Q')


def charges(j):
    low = 9*BASE[j]-86*30-30*33
    cap = low+9*(HEADER[1][j]+HEADER[4][j])+34
    return low,cap


def one(j):
    low,cap = charges(j)
    ends,states,labels = frontier(j,low,cap,9,86,30)
    assert len(ends)==(272,351,365)[j]
    print('One lead',j,'states',states,'labels',labels,'end pairs',len(ends),flush=True)
    lines = ['scalars,bytes,interval_bits,formula_bits']
    specials = set()
    for (k,m),value in sorted(ends.items()):
        n = m+k
        bits,residue = divmod(value+low+86*k+30*m,9)
        r = recipe(m,n,j)
        assert not residue and r and r.bits<=bits
        if r.special:
            assert r.bits==bits and value+9*min(h[j] for h in HEADER.values())>cap-low
            specials.add((m,n))
        lines.append(f'{m},{n},{bits},{r.bits}')
    assert specials==({(39,77),(40,79)} if j==1 else set())
    Path(f'out/joint-lengths-{j}.csv').write_text('\n'.join(lines)+'\n')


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
    binary = TMP/'joint'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    for j,(f,r) in enumerate(LIMITS):
        multi_lead.dominance(j)
        restart = 9*(12+max(h[j] for h in HEADER.values()))
        assert f+r+2-restart==charges(j)[1]
        run([binary,str(f),str(r),str(j),'joint',TMP],check=True)
        print('Multiple-lead adjusted bound',charges(j)[1],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    for j in range(3):
        one(j)
    examples()
    multiple()
