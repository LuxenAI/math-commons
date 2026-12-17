"""A 12-Hanzi loop on a two-character C++ lead. Both plans declare ECIs."""
from csv import writer
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import fraction, version
from native_exact import shortest
from native_pair import cells
from optimize import band_of, capacity
from projection import SET
from queue_cost import read
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-dot'
# Level, loop count, extra two-cell turn, versions, and optimum bit counts.
SAMPLES = [
    ('L',35,False,39,25,21722,10154),
    ('M',25,False,38,25,16322,7994),
    ('Q',17,True,39,27,12028,6464),
    ('H',13,False,40,29,9842,5558),
]


def pieces():
    sections = {}
    for line in (ROOT/'native_dot.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            sections[name] = []
        else:
            c,e,m,h = line.split()
            sections[name].append((c,int(e),int(m),bytes.fromhex(h)))
    return tuple(sections[k] for k in ('prefix','cycle','suffix'))


def advance(rows,q=''):
    p = b''
    peak = len(q)
    for c,e,m,w in rows:
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        peak = max(peak,len(q))
    assert not p
    return q,peak


def turn(suffix):
    # One additional rotation on assignment 20 when the queue is 蠑偏.
    i = 37
    assert ''.join(r[0] for r in suffix[i:i+2])=='蠑偏'
    extra = [('蠑',20,8,b'\xe5\xbc'),('偏',20,8,b'\x95\xce')]
    assert advance(extra,'蠑偏')==('蠑偏',2)
    assert advance(suffix[:i],'·←')[0]=='蠑偏'
    return suffix[:i]+extra+suffix[i:]


def structure():
    h,c,t = pieces()
    assert (len(h),len(c),len(t))==(27,12,59)
    assert ''.join(row[0] for row in c)=='·←·∩·℃·⊥·￥·＄'
    assert advance(h)==('·←',2)
    assert advance(c,'·←')==('·←',2)
    assert advance(t,'·←')==advance(turn(t),'·←')==('',3)
    for i,(char,e,m,w) in enumerate(c):
        assert m==13 and e==(28 if char=='℃' else 30)
        assert {a for a in SET if single(a,w)==char}=={29 if i%2 else 30}
    print('Queue ·←, peak 3, cycle pages 30 except ℃ on 28')
    print('Aligned pages alternate 30 and 29 on every cycle cell')


def rows(n,extra=False):
    h,c,t = pieces()
    return h+c*n+(turn(t) if extra else t)


def prices(n,extra):
    delta = 26 if extra else 0
    aligned = (2582+486*n,2712+516*n,2822+540*n)
    best = (2490+212*n,2594+216*n,2698+220*n)
    return tuple(tuple(p+delta for p in v) for v in (aligned,best))


def plans(n,extra):
    data = rows(n,extra)
    text = ''.join(r[0] for r in data)
    raw = b''.join(r[3] for r in data)
    tape = list(cells(text,raw))
    assert tape==[(m,c,w) for c,e,m,w in data]
    result = [tuple(shortest(text,tape,b,aligned=a) for b in range(3))
              for a in (True,False)]
    costs = tuple(tuple(p.bits for p in branch) for branch in result)
    assert costs==prices(n,extra),(n,extra,costs)
    return text,raw,result


def scan():
    # Each internal cycle cell in an aligned reading changes assignment.
    # Count just 12 ECI bits, 12 header bits and 13 payload bits.
    limit = (capacity(40,'L')//37+1)//12
    assert (12*(limit+1)-1)*37>capacity(40,'L')
    options = {e:[] for e in 'LMQH'}
    with (OUT/'prices.csv').open('w',encoding='ascii',newline='') as file:
        sheet = writer(file,lineterminator='\n')
        sheet.writerow(['n','extra','aligned_1','aligned_10','aligned_27','best_1','best_10','best_27']+
                       [f'{e}_{kind}' for e in options for kind in ('aligned','best')])
        for n in range(limit+1):
            for extra in (False,True):
                plans(n,extra)
                a,b = prices(n,extra)
                row = [n,int(extra),*a,*b]
                for e,items in options.items():
                    v,u = version(a,e),version(b,e)
                    if v<=40:
                        items.append((fraction(v,u),n,extra,v,u))
                    row.extend((v,u))
                sheet.writerow(row)
    print('Both templates checked for every repeat count from 0 through',limit)
    for e,n,extra,v,u,x,y in SAMPLES:
        assert (fraction(v,u),n,extra,v,u) in options[e]
        assert min(options[e])[0]==fraction(v,u)
        print(e,'minimum area fraction',fraction(v,u),
              'maximum version drop',max(i-j for _,_,_,i,j in options[e]))


def images():
    for e,n,extra,v,u,x,y in SAMPLES:
        text,raw,branches = plans(n,extra)
        data = rows(n,extra)
        route = [(e,m,b''.join(part[-1] for part in run))
                 for (e,m),run in groupby(data,key=lambda item:item[1:3])]
        assert len(stream(u,route))==y
        (OUT/f'{e}-input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        for tag,ver,bits,group in zip(('aligned','best'),(v,u),(x,y),branches,strict=True):
            p = group[band_of(ver)]
            assert p.bits==bits==len(stream(ver,p.segments))
            assert p.segments[0][0]>0
            (OUT/f'{e}-{tag}.png').write_bytes(render(text,raw,e,ver,p.segments))
            (OUT/f'{e}-{tag}.segments').write_text(
                ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in p.segments),encoding='ascii')
        print(e,n,'repeats, extra',extra,len(text),'scalars',len(raw),'bytes',
              v,'to',u,x,'to',y,'bits, both images verified')


def check():
    OUT.mkdir(parents=True,exist_ok=True)
    structure()
    scan()
    images()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
