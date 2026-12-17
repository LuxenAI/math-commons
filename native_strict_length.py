"""Fewest cells for all 97 sharp version reductions at completed lead two."""
from csv import reader,writer
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED,ZipFile

from emit import render,stream
from hanzi_bound import version
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from native_strict_peak import OUT as BASE,graph,save
from native_tuned import follow
from optimize import band_of,capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'
SUPPORT = {
    (1,1):[(0,1,41,250),(1,2,50,1060),(5,7,127,4550),
           (14,17,249,11796),(191,143,0,136410),(1,0,0,2200)],
    (2,1):[(0,1,43,268),(1,2,54,1096),(5,7,141,4676),
           (15,17,251,12641),(200,143,0,143951),(1,0,0,2200)],
    (2,2):[(0,1,43,268),(1,2,52,1086),(5,7,131,4626),
           (5,6,88,4243),(25,19,0,17958),(1,0,0,2296)],
}


def pairs():
    # Only the version pair determines a query. Earlier prices and lengths
    # are used for the comparison after the new search has finished.
    result = {}
    with (BASE/'native-strict-peak.csv').open(encoding='ascii',newline='') as f:
        data = reader(f)
        next(data)
        for e,*values in data:
            v,n,_,u,y = map(int,values)
            if v>u:
                assert 10<=u<v<=40
                result[e,v] = u,n,y
    assert len(result)==97
    return result


def solve(targets):
    results = {}
    with TemporaryDirectory() as tmp:
        data,exe = Path(tmp)/'graph',Path(tmp)/'length'
        graph(data)
        run(['g++','-std=c++17','-O3',ROOT/'native_strict_length.cpp','-o',exe],check=True)
        for (ax,ay),expected in SUPPORT.items():
            req = [(e,v,capacity(v-1,e)+1,capacity(u,e))
                   for (e,v),(u,_,_) in targets.items()
                   if (band_of(v-1),band_of(u))==(ax,ay)]
            inp = f'{ax} {ay}\n'+''.join(f'{x} {y}\n' for _,_,x,y in req)
            lines = iter(check_output([exe,data],input=inp,text=True).splitlines())
            def row():
                return tuple(map(int,next(lines).split()))
            assert [row() for _ in expected]==expected
            print('Widths',ax,ay,'pairs',len(req),'bounds',expected)
            for e,v,x,y in req:
                i,j,lower,n,X,Y,count = row()
                assert (i,j)==(x,y) and X>=x and Y<=y
                assert lower==max((f+b*x-a*y+c-1)//c for a,b,c,f in expected if c)
                assert lower<=n<=y//13 and count>=n+1
                walk = []
                for _ in range(n):
                    c,t,m,w = row()
                    walk.append((chr(c),t,m,w.to_bytes(2,'big')))
                assert all(a*Y-b*X+c*n>=f for a,b,c,f in expected)
                results[e,v] = lower,walk,X,Y,count
            assert next(lines,None) is None
    assert results.keys()==targets.keys()
    return results


def verify_input(e,v,u,walk,X,Y,archive,*,strict=True,key=None):
    text = ''.join(c for c,_,_,_ in walk)
    raw = b''.join(w for _,_,_,w in walk)
    data = list(cells(text,raw))
    cap = 2 if strict else 3
    assert not strict or '·' not in text
    assert data==[(m,c,w) for c,_,m,w in walk]
    queue,peak = follow(walk)
    assert not queue and 0<peak<=cap
    proposed = [(a,m,b''.join(t[3] for t in part))
                for (a,m),part in groupby(walk,key=lambda t:t[1:3])]
    assert len(stream(u,proposed))==Y
    stem = key or f'{e}-{v}'
    save(archive,stem+'.txt',text+'\n'+raw.hex()+'\n')
    for aligned,label,k in ((True,'aligned',v),(False,'best',u)):
        plans = [shortest(text,data,b,aligned=aligned) for b in range(3)]
        assert version([p.bits for p in plans],e)==k
        p = plans[band_of(k)]
        assert len(stream(k,p.segments))==p.bits
        if aligned:
            assert plans[band_of(v-1)].bits==X and route_peak(text,raw,p)==0
            actual = p.bits
        else:
            assert p.bits==Y and 0<route_peak(text,raw,p)<=cap
        save(archive,stem+'-'+label+'.png',render(text,raw,e,k,p.segments))
        save(archive,stem+'-'+label+'.segments',
             ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in p.segments))
    return actual


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    targets = pairs()
    results = solve(targets)
    OUT.mkdir(exist_ok=True,parents=True)
    shorter = saved = direct = visits = 0
    with (OUT/'native-strict-length.csv').open('w',encoding='ascii',newline='') as f, \
            ZipFile(OUT/'native-strict-length.zip','w',compression=ZIP_DEFLATED) as z:
        csv = writer(f)
        csv.writerow(('level','aligned_version','minimum_version','minimum_cells',
                      'aligned_bits','minimum_bits_at_minimum_cells','earlier_cells',
                      'minimum_bits_any_length','aligned_bits_at_previous_widths',
                      'initial_length_bound','labels'))
        for (e,v),(u,old,price) in targets.items():
            lower,walk,X,Y,count = results[e,v]
            n = len(walk)
            assert n<=old and Y>=price and (n==old)==(Y==price)
            actual = verify_input(e,v,u,walk,X,Y,z)
            csv.writerow((e,v,u,n,actual,Y,old,price,X,lower,count))
            print(e,v,'to',u,'cells',n,'prices',actual,Y,'earlier cells',old,
                  'initial bound',lower,'labels',count)
            shorter += n<old
            saved += old-n
            direct += lower==n
            visits += count
    assert len(z.namelist())==485
    assert (shorter,saved,direct)==(93,885,65)
    assert {(e,v) for (e,v),(u,_,_) in targets.items() if v-u>=5}=={('L',40)}
    _,walk,X,Y,_ = results['L',40]
    assert (len(walk),X,Y)==(536,22508,18440)
    print('Verified 97 inputs, 194 images and 194 segment lists')
    print('Shorter',shorter,'cells saved',saved,'at source bound',direct,'labels',visits)


if __name__=='__main__':
    verify()
