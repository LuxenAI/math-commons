"""Compute all nondominated QR input lengths and prices at completed lead three."""
from argparse import ArgumentParser
from csv import DictReader,writer
from hashlib import sha256
from io import StringIO
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED,ZipFile

from emit import stream
from native_limit import table
from native_open_length import (BANDS,CUTOFF,DATA as LENGTHS,FILES as ORIGINAL,
                                OUT,ROOT,STATES,ceilings,problem,verify_input)
from native_residue import transitions
from native_strict_peak import save
from native_tuned import follow
from optimize import band_of,capacity

DATA = OUT/'native-frontier.csv'
FILES = OUT/'native-frontier.zip'
SUFFIXES = ('.txt','-aligned.png','-aligned.segments','-best.png','-best.segments')


def targets():
    queries = {}
    with LENGTHS.open(encoding='ascii') as f:
        for r in DictReader(f):
            e = r['level']
            v,u,n,y,end,p = (int(r[k]) for k in ('aligned_version','minimum_version',
                'minimum_cells','minimum_bits_at_minimum_cells','earlier_cells','minimum_bits_any_length'))
            assert y>=p and n<=end and (n<end or y==p)
            queries[e,v,u] = n,y,end,p
    assert len(queries)==102
    return queries


def solve():
    local = list(table())
    states = set(map(int,STATES.read_text(encoding='ascii').split()))
    assert len(states)==5826
    raw = transitions(local,states=states)
    queries = targets()
    curves,walks = {},{}
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'frontier'
        run(['g++','-O3','-std=c++17',ROOT/'native_open_length.cpp','-o',exe],check=True)
        for band in BANDS:
            i,j,_,_,floor = band
            src,coeffs,vertices,edges = problem(local,raw,band)
            cases = [(e,v,u,capacity(v-1,e)+1,*q) for (e,v,u),q in queries.items()
                     if (band_of(v-1),band_of(u))==(i,j)]
            src += ''.join(f'{x} {n} {y} {t} {p}\n' for e,v,u,x,n,y,t,p in cases)
            lines = iter(check_output([exe,'--frontier'],text=True,input=src).splitlines())
            def nums():
                return tuple(map(int,next(lines).split()))
            bounds = [nums() for _ in coeffs]
            assert [q[:3] for q in bounds]==coeffs and bounds[1][3]==floor
            visits = top = changes = 0
            for e,v,u,x,n,y,end,p in cases:
                prices = [y]
                for size in range(n+1,end+1):
                    if y==p:
                        prices.append(p)
                        continue
                    upper = ceilings(e,v,u,size,y-1)[0]
                    assert upper<CUTOFF
                    top = max(top,upper)
                    row = nums()
                    visits += row[-1]
                    if not row[0]:
                        assert len(row)==2
                        prices.append(y)
                        continue
                    a,b,c,k,X,Y,count = row
                    assert (a,b,c,k)==(x,y-1,n,size)
                    assert X>=x and p<=Y<y and count>0
                    assert all(A*Y-B*X+C*k>=F for A,B,C,F in bounds)
                    route = []
                    for _ in range(k):
                        h,page,m,w = nums()
                        route.append((chr(h),page,m,w.to_bytes(2,'big')))
                    queue,peak = follow(route)
                    assert not queue and 1<=peak<=3
                    seg = [(page,m,b''.join(t[3] for t in part))
                           for (page,m),part in groupby(route,key=lambda t:t[1:3])]
                    assert len(stream(u,seg))==Y
                    walks[e,v,size] = u,X,Y,route
                    changes += 1
                    y = Y
                    prices.append(y)
                assert len(prices)==end-n+1 and prices[-1]==p
                curves[e,v,u] = n,prices
            assert next(lines,None) is None
            print('Widths',i,j,'cases',len(cases),'further points',changes,
                  'labels',visits,'B ceiling',top,flush=True)
    assert curves.keys()==queries.keys() and len(walks)==557
    return curves,walks


def output(curves):
    buf = StringIO()
    out = writer(buf,lineterminator='\n')
    out.writerow(('level','aligned_version','minimum_version','minimum_cells','last_cells','prices_by_limit'))
    count = points = 0
    for (e,v,u),(n,prices) in sorted(curves.items()):
        out.writerow((e,v,u,n,n+len(prices)-1,' '.join(map(str,prices))))
        count += len(prices)
        points += len(set(prices))
    assert (count,points)==(743,659)
    data = buf.getvalue().encode('ascii')
    print('Length limits',count,'nondominated pairs',points,'unchanged prices',count-points)
    print('Expanded CSV SHA256',sha256(data).hexdigest())
    return data


def images(curves,walks):
    # Reuse the already verified shortest pair at the head of each curve.
    with ZipFile(ORIGINAL) as earlier,ZipFile(FILES,'w',compression=ZIP_DEFLATED) as dest:
        for (e,v,u),(n,prices) in sorted(curves.items()):
            name = f'{e}-{v}'
            for suffix in SUFFIXES:
                save(dest,f'{name}-{n}'+suffix,earlier.read(name+suffix))
            for k in range(n+1,n+len(prices)):
                if prices[k-n]==prices[k-n-1]:
                    continue
                t,X,Y,route = walks[e,v,k]
                assert t==u and Y==prices[k-n]
                verify_input(e,v,u,route,X,Y,dest,strict=False,key=f'{name}-{k}')
        assert len(dest.namelist())==3295


def verify(search_only=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    curves,walks = solve()
    data = output(curves)
    if search_only:
        assert DATA.read_bytes()==data
    else:
        images(curves,walks)
        DATA.write_bytes(data)
        print('Archive points 659 images 1318 files 3295')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--search-only',action='store_true',help='Check the prices without creating images')
    verify(**vars(parser.parse_args()))
