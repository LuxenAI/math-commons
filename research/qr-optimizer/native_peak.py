"""Sharp grid and version ceilings with a two-character reader lead."""
from csv import writer
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from core_native_align import native
from core_native_shift import graph
from emit import render, stream
from hanzi_bound import fraction, version
from native_cycle import CYCLES
from native_exact import shortest
from native_exact_check import costs, peak, sample
from native_pair import cells
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-peak'
# Widths of the two prices, coefficients a,b,c in b Y >= a X + c.
RULES = [(19,25,17958),(143,200,143951),(143,191,136410)]
# Label, level, cycle copies, frame adjustment, aligned and best versions.
EXAMPLES = [
    ('area','L',25,'double',28,24),
    ('drop','L',56,'漢汉汉',40,35),
    ('area','M',19,'',29,25),
    ('area','Q',21,'',36,32),
    ('area','H',16,'漢'*8,38,34),
    ('fill','L',31,'close',30,26),
]


def frame(n,adjust):
    _,_,rows = sample('peak_frame')
    assert len(rows)==87 and peak(rows)==2
    _,chars,h = CYCLES[8]
    part = list(cells(chars,bytes.fromhex(h)))
    loop = [(c,e,m,w) for (m,c,w),e in zip(part,(29,29,29,20,20,20,20,29),strict=True)]
    rows[4:4] = loop*n
    if adjust=='double':
        rows.insert(4,loop[0])
    elif adjust=='close':
        assert rows[-3]==('豈',26,8,bytes.fromhex('e6af'))
        rows[-3:-2] = [('豈',29,8,bytes.fromhex('e6af')),('姣',26,13,bytes.fromhex('e6af'))]
    else:
        for c in adjust:
            rows.append({'漢':('漢',20,8,bytes.fromhex('8abf')),
                         '汉':('汉',29,13,bytes.fromhex('baba'))}[c])
    assert peak(rows)==2
    t = ''.join(c for c,e,m,w in rows)
    r = b''.join(w for c,e,m,w in rows)
    assert list(cells(t,r))==[(m,c,w) for c,e,m,w in rows]
    return t,r


def route_peak(t,r,p):
    labels = [(e,m) for e,m,w in p.segments for _ in range(len(w)//2)]
    return peak([(c,e,m,w) for (mode,c,w),(e,m) in zip(cells(t,r),labels,strict=True)])


def examples():
    for tag,e,n,adjust,v,u in EXAMPLES:
        stem = f'{e}-{tag}'
        t,r = frame(n,adjust)
        data = list(cells(t,r))
        aligned,shifted = [tuple(shortest(t,data,b,aligned=flag) for b in range(3))
                           for flag in (True,False)]
        assert (version(costs(aligned),e),version(costs(shifted),e))==(v,u)
        x,y = aligned[band_of(v)],shifted[band_of(u)]
        assert (route_peak(t,r,x),route_peak(t,r,y))==(0,2)
        if tag=='fill':
            assert (x.bits,y.bits)==(capacity(30,'L'),capacity(26,'L'))
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for name,p,k in [('aligned',x,v),('best',y,u)]:
            assert len(stream(k,p.segments))==p.bits
            image = render(t,r,e,k,p.segments)
            (OUT/f'{stem}-{name}.png').write_bytes(image)
            (OUT/f'{stem}-{name}.segments').write_text(''.join(
                f'{a} {m} {w.hex()}\n' for a,m,w in p.segments),encoding='ascii')
        print(stem,len(r),'bytes',v,'to',u,'bits',x.bits,'to',y.bits,'peak two')


def targets():
    # Reject every improvement exceeding either record. A 2054-bit
    # lower bound on shifts excludes the entire first count band.
    rows,checks = [],[]
    for e in 'LMQH':
        pairs = [(v,u) for _,level,_,_,v,u in EXAMPLES if level==e]
        area = min(fraction(v,u) for v,u in pairs)
        gap = max(v-u for v,u in pairs)
        assert capacity(9,e)<2054
        count = 0
        for u in range(10,40):
            for v in range(u+1,41):
                if v-u<=gap and fraction(v,u)>=area:
                    continue
                # An aligned v needs to miss the preceding capacity at
                # the widths of v-1, even at a count-width boundary.
                idx = 0 if u>=27 else 1 if v>=28 else 2
                a,b,c = RULES[idx]
                x,y = capacity(v-1,e)+1,capacity(u,e)
                margin = b*y-a*x-c
                rows.append((e,v,u,x,y,a,b,c,margin))
                if margin>=0:
                    checks.append((idx,x,y))
                    count += 1
        print(e,'least remaining fraction',area,'maximum version drop',gap,'extra checks',count)
    assert (1,13881,10960) in checks
    with (OUT/'excluded.csv').open('w',encoding='ascii',newline='') as fp:
        sheet = writer(fp,lineterminator='\n')
        sheet.writerow(['level','aligned_version','best_version','X_min','Y_max','a','b','c','margin'])
        sheet.writerows(rows)
    print('Total candidates',len(rows),'requiring a budget search',len(checks))
    return checks


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    examples()
    checks = targets()
    table = graph(native()[0],annotated=True)
    payload = str(table.count('\n'))+'\n'+table+str(len(checks))+'\n'
    payload += ''.join(f'{idx} {x} {y}\n' for idx,x,y in checks)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'peak'
        run(['g++','-std=c++17','-O3',ROOT/'native_peak.cpp','-o',exe],check=True)
        print(check_output([exe],input=payload,text=True),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
