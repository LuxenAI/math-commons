"""Shortest inputs for all 102 minimum-grid reductions at completed lead three."""
from collections import Counter
from csv import writer
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED,ZipFile

from native_atlas import load,OUT
from native_cover import candidate
from native_frontier_counts import joint as max_gain
from native_dot import pieces
from native_length_cut import CUTOFF,DATA as STATES,ROOT
from native_limit import pages,table
from native_records import COVER,WIDE_COVER,EXACT,SHIFT_OVERHEAD,SEGMENTS
from native_residue import transitions
from native_short import OPENER,step
from native_strict_length import verify_input
from native_ties import BANDS
from optimize import band_of,capacity

DATA = OUT/'native-open-length.csv'
FILES = OUT/'native-open-length.zip'


def graph(local,raw,i,j):
    # Aligned edges agree immediately. A single representative suffices
    # for each (actual page, mode, set of possible aligned pages).
    normal = {}
    for p,c,r,t,e,m,w in local:
        if not p and not r and t==c and c:
            normal.setdefault((e,m,pages(m,w)),(chr(c),e,m,w))
    assert len(normal)==5
    boundary = [(0,label,cell) for label,cell in normal.items()]
    c,e,m,w = pieces()[0][0]
    assert (c,e)==('”',15)
    boundary.append((OPENER,(e,m,pages(m,w)),(c,e,m,w)))
    empty = (0,0,0)
    source = (0,((empty,0),),empty,False)
    states,ids = [source],{source:0}
    net,ends = [],[]
    for u,row,last,seen in states:
        adj = []
        if u==0 and seen:
            ends.append(len(net))
        for v,label,cell in (raw[u] if u else boundary):
            r,t,x,y = step(i,j,row,last,label)
            key = v,r,t,seen or bool(v)
            if key not in ids:
                ids[key] = len(states)
                states.append(key)
            adj.append((ids[key],x,y,cell))
        net.append(adj)
    expected = {5826:(17010,48371),715:(1648,4063)}
    assert len(ends)==10 and (len(net),sum(map(len,net)))==expected[len(raw)]
    return net,ends


def supports(i,j,ax,ay):
    # aY - bX + cn. The 12-cell period adds 12h to X and at least
    # 12*18 to Y. Every bound is checked on every edge of the graph.
    h = 41+2*i
    yield 1,0,0
    yield ay,ax,0
    for a,b in [(1,1),(1,2),(1,3),(0,1),(2,1),(3,2),(4,3),(5,3),
                (2,3),(3,4),(7,4),(9,4)]:
        yield a,b,max(0,h*b-18*a)


def problem(local,raw,band):
    i,j,ax,ay,floor = band
    net,ends = graph(local,raw,i,j)
    edges = sum(map(len,net))
    coeffs = list(supports(i,j,ax,ay))
    src = f'{len(net)} {edges} {len(ends)}\n'+' '.join(map(str,ends))+'\n'
    src += ''.join(f'{u} {v} {e} {m} {int.from_bytes(w,"big")} {ord(ch)} {x} {y}\n'
                   for u,adj in enumerate(net) for v,x,y,(ch,e,m,w) in adj)
    src += ''.join(f'{a} {b} {d}\n' for a,b,d in coeffs)+'-1\n'
    return src,coeffs,len(net),edges


def solve(exe,local,raw,rows,band):
    i,j,ax,ay,floor = band
    src,coeffs,vertices,edges = problem(local,raw,band)
    tests = [(e,v,capacity(v-1,e)+1,capacity(u,e))
             for (e,v),(_,_,u,_,_) in rows.items()
             if v>u and (band_of(v-1),band_of(u))==(i,j)]
    src += ''.join(f'{x} {y}\n' for e,v,x,y in tests)
    print('Widths',i,j,'vertices',vertices,'edges',edges,'targets',len(tests),flush=True)
    lines = iter(check_output([exe],text=True,input=src).splitlines())
    def nums():
        return tuple(map(int,next(lines).split()))
    bounds = [nums() for _ in coeffs]
    assert [q[:3] for q in bounds]==coeffs and bounds[1][3]==floor
    print('Supporting inequalities',bounds)
    for e,v,x,y in tests:
        X0,Y0,lo,n,X,Y,count = nums()
        assert (x,y)==(X0,Y0) and X>=x and Y<=y
        assert lo==max((f+b*x-a*y+c-1)//c for a,b,c,f in bounds if c)
        assert lo<=n<=y//13 and count>=n+1
        assert all(a*Y-b*X+c*n>=f for a,b,c,f in bounds)
        walk = []
        for _ in range(n):
            ch,p,m,w = nums()
            walk.append((chr(ch),p,m,w.to_bytes(2,'big')))
        yield (e,v),(lo,n,X,Y,count,walk)
    assert next(lines,None) is None


def ceilings(e,v,u,n,budget):
    """Upper bounds on four isolated scores within the full input budgets."""
    x = capacity(v-1,e)+1
    wide = x if v>=28 else x+2*max(1,(x-13*n+29)//30)
    m = budget
    if u>=27:
        m = min(m-2*SEGMENTS,(15*budget+13*n)//16)
    # r <= floor((m + 8Xwide - 18 - T)/373). Xwide - 2r
    # cannot drop when Xwide increases by two. Try both parities.
    mid = min(z-2*min(n,(m+8*z-18-SHIFT_OVERHEAD)//373) for z in (wide,wide+1))
    if v<=27:
        mid = max(mid,x)
    return (25*n+m-mid,43*m-18*mid,5*m-2*wide,
            27*budget-11*wide if u>=27 else None)


def scope(upper,e,v,u,n,y):
    gain,a,d,w = upper
    assert gain<CUTOFF
    if gain<2074 or a<EXACT or d<COVER or (w is not None and w<WIDE_COVER):
        return 'any'
    return 'any' if max_gain(e,v,u,n,y)<2074 else '3'


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = load()
    states = set(map(int,STATES.read_text(encoding='ascii').split()))
    assert len(states)==5826 and candidate()<=states
    assert sha256(STATES.read_bytes()).hexdigest()=='e2df17188486c43b36cd8128c70916737a74c93f19d2e3f519543a3a21d4a3e7'
    print('Length residuals',len(states),sha256(STATES.read_bytes()).hexdigest())
    local = list(table())
    raw = transitions(local,states=states)
    results = {}
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'length'
        run(['g++','-O3','-std=c++17',ROOT/'native_open_length.cpp','-o',exe],check=True)
        for band in BANDS:
            results.update(solve(exe,local,raw,rows,band))
    assert len(results)==102
    scopes = Counter()
    saved = shorter = visits = direct = 0
    with ZipFile(FILES,'w',compression=ZIP_DEFLATED) as z,DATA.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('level','aligned_version','minimum_version','minimum_cells','aligned_bits',
                      'minimum_bits_at_minimum_cells','earlier_cells','minimum_bits_any_length',
                      'aligned_bits_at_previous_widths','initial_length_bound','labels',
                      'length_lead_cap','joint_lead_cap','shorter_B_ceiling','cheaper_B_ceiling'))
        for (e,v),(lo,n,X,Y,count,walk) in results.items():
            old,_,u,bits,_ = rows[e,v]
            assert n<=old and Y>=bits and (n<old or Y==bits)
            less = ceilings(e,v,u,n-1,capacity(u,e))
            cheap = ceilings(e,v,u,n,Y-1)
            length = scope(less,e,v,u,n-1,capacity(u,e))
            joint = 'any' if length==scope(cheap,e,v,u,n,Y-1)=='any' else '3'
            scopes[length,joint] += 1
            if all(c!="·" for c,*_ in walk):
                print("No middle dot",e,v,n,Y)
            actual = verify_input(e,v,u,walk,X,Y,z,strict=False)
            out.writerow((e,v,u,n,actual,Y,old,bits,X,lo,count,length,joint,less[0],cheap[0]))
            print(e,v,'to',u,'cells',n,'prices',actual,Y,'earlier cells',old,
                  'B ceilings',less[0],cheap[0],'length',length,'joint',joint)
            saved += old-n
            shorter += old>n
            visits += count
            direct += lo==n
    assert len(z.namelist())==510
    assert (shorter,saved,direct)==(96,641,11)
    print('Checked 102 comparisons, 204 images and 204 segment lists')
    print('Shorter',shorter,'cells saved',saved,'at source bound',direct,'labels',visits)
    print('Length and joint scopes',sorted(scopes.items()))


if __name__=='__main__':
    verify()
