"""Twelve closed lead-four examples without a middle dot. Check all fixed prices."""
from itertools import groupby
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from emit import render,stream
from hanzi_bound import version
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from native_tuned import follow
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out/native-strict-five'
# n, X, Y, first full rotation offset, repeats, aligned and optimized versions
EXAMPLES = {
    'L-36':(466,18450,15078,107,7,36,32),
    'L-37':(490,19482,15850,107,7,37,33),
    'L-38':(520,20532,16620,118,8,38,34),
    'L-39':(544,21624,17436,113,9,39,34),
    'L-39-short':(535,21627,17511,114,9,39,34),
    'L-40':(565,22497,18081,107,9,40,35),
    'L-33':(398,15646,12994,115,5,33,29),
    'L-34':(423,16571,13691,124,5,34,30),
    'L-35':(446,17530,14398,118,6,35,31),
    'M-38':(407,15943,13219,115,5,38,34),
    'M-39':(429,16829,13877,115,5,39,35),
    'M-40':(448,17736,14556,112,6,40,36),
}


def inputs():
    lines = (ROOT/'native_strict_five.txt').read_text(encoding='utf8').splitlines()
    assert len(lines)==4*len(EXAMPLES)
    for i,key in enumerate(EXAMPLES):
        header,text,h,p = lines[4*i:4*i+4]
        assert header=='['+key+']' and '·' not in text
        raw = bytes.fromhex(h)
        data = list(cells(text,raw))
        rows = [(c,e,m,w) for (m,c,w),e in zip(data,bytes.fromhex(p),strict=True)]
        yield key,text,raw,data,rows


def check_cycle(rows,i,k):
    head,loop,tail = rows[:i],rows[i:i+36],rows[i+36*k:]
    assert rows==head+loop*k+tail
    q,peak = follow(head)
    assert len(q)==peak==4
    assert follow(loop,q,periodic=True)==(q,4)
    assert follow(tail,q)==('',4)
    pairs = list(zip(loop,loop[1:]+loop[:1]))
    assert sum(a[2]!=b[2] for a,b in pairs)==34
    assert sum(a[1]!=b[1] for a,b in pairs)==2
    assert all(a[2]!=b[2] or a[1]==b[1] for a,b in pairs)
    # Check both increments from the actual cyclic stream.
    dx = dy = 0
    for a,b in pairs:
        h = 16+4*(b[2]==13)
        dx += 13+(12+h)*(a[2]!=b[2])
        dy += 13+12*(a[1]!=b[1])+h*(a[1:3]!=b[1:3])
    assert (dx,dy)==(1488,1104)
    return q


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    for key,text,raw,data,rows in inputs():
        n,x,y,i,k,v,u = EXAMPLES[key]
        assert len(data)==n and follow(rows)==('',4)
        e = key[0]
        q = check_cycle(rows,i,k)
        proposal = [(e,m,b''.join(t[3] for t in part))
                    for (e,m),part in groupby(rows,key=lambda row:row[1:3])]
        assert len(stream(u,proposal))==y
        (OUT/f'{key}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        for flag,label,ver,bits in ((True,'aligned',v,x),(False,'best',u,y)):
            plans = [shortest(text,data,b,aligned=flag) for b in range(3)]
            assert version([p.bits for p in plans],e)==ver
            plan = plans[2]
            assert len(stream(ver,plan.segments))==plan.bits==bits
            assert route_peak(text,raw,plan)==(0 if flag else 4)
            assert capacity(ver-1,e)<bits<=capacity(ver,e)
            (OUT/f'{key}-{label}.png').write_bytes(render(text,raw,e,ver,plan.segments))
            (OUT/f'{key}-{label}.segments').write_text(
                ''.join(f'{a} {b} {w.hex()}\n' for a,b,w in plan.segments),encoding='ascii')
        print(key,n,'cells',k,'turns at',q,'prices',x,y,'versions',v,u,
              'overflow',x-capacity(v-1,e),'spare',capacity(u,e)-y)
    assert EXAMPLES['L-40'][1]==capacity(39,'L')+1
    with ZipFile(OUT.with_suffix('.zip'),'w') as z:
        for p in sorted(OUT.iterdir()):
            info = ZipInfo(p.name)
            info.compress_type = ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
        assert len(z.namelist())==60


if __name__=='__main__':
    verify()
