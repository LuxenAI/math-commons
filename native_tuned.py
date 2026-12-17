"""Two closed peak-four QR witnesses with a sharp 36-cell period."""
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from native_exact import shortest
from native_pair import cells
from native_period import graph
from optimize import band_of
from projection import SET
from queue_cost import read
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-tuned'
SEED = '圉嗲怫圊'


def sample():
    parts = {}
    for line in (ROOT/'native_tuned.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            c,e,m,h = line.split()
            parts[name].append((c,int(e),int(m),bytes.fromhex(h)))
    assert {k:len(v) for k,v in parts.items()}==dict(start=117,period=36,end=93,short=89)
    return parts


def follow(rows,q='',*,periodic=False):
    """Compare C++ output to JS one cell at a time, including incomplete UTF-8."""
    p = b''
    peak = len(q)
    for c,e,m,w in rows:
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        peak = max(peak,len(q))
        if periodic:
            assert not p and len(q)==4
    assert not p
    return q,peak


def check_period(loop):
    assert follow(loop,SEED,periodic=True)==(SEED,4)
    for c,e,m,w in loop:
        assert {a for a in SET if single(a,w)==c}=={20 if m==8 else 29}
    pairs = list(zip(loop,loop[1:]+loop[:1]))
    changes = sum(a[2]!=b[2] for a,b in pairs)
    switches = sum(a[1]!=b[1] for a,b in pairs)
    assert (changes,switches)==(34,2)
    assert all(a[2]!=b[2] or a[1]==b[1] for a,b in pairs)
    print('Period queue',SEED,'mode and page changes',changes,switches,
          'cyclic saving',12*(changes-switches))


def image_pair(parts,end,n,folder,expected):
    assert follow(parts[end],SEED)==('',4)
    rows = parts['start']+parts['period']*n+parts[end]
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    tape = list(cells(text,raw))
    assert tape==[(m,c,w) for c,e,m,w in rows]
    proposed = tuple((e,m,b''.join(t[3] for t in part))
                     for (e,m),part in groupby(rows,key=lambda t:t[1:3]))
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for aligned,label,(v,bits) in zip((True,False),('aligned','best'),expected,strict=True):
        plans = [shortest(text,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v
        plan = plans[band_of(v)]
        assert len(stream(v,plan.segments))==plan.bits==bits
        # Inspect the unrestricted optimum itself, with no assumed lead cap.
        if not aligned:
            assert proposed==plan.segments
        labels = [(a,m,w[k:k+2]) for a,m,w in plan.segments for k in range(0,len(w),2)]
        trace = [(c,a,m,w) for c,(a,m,w) in zip(text,labels,strict=True)]
        q,peak = follow(trace)
        assert not q and peak==(0 if aligned else 4)
        path = folder/f'{label}.png'
        path.write_bytes(render(text,raw,'L',v,plan.segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
        print(n,'turns',len(text),'cells',label,prices,'peak',peak,f'{v}-L verified')


def check():
    parts = sample()
    words = graph()
    assert all((c,w) in words and w!=bytes.fromhex('815c')
               for rows in parts.values() for c,e,m,w in rows)
    assert follow(parts['start'])==(SEED,4)
    check_period(parts['period'])
    image_pair(parts,'end',10,OUT,((40,22502),(35,18262)))
    image_pair(parts,'short',4,OUT.with_name('native-tuned-short'),((30,13282),(26,10830)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
