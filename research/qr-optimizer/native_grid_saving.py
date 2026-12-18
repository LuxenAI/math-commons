"""Largest unpadded saving while attaining the smallest grid at every reduced start."""
from csv import DictReader,writer
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from native_limit import table
from native_max_saving import BANDS,COVER,DATA as PRIOR,OUT,SOURCE,example,queries,solve
from native_records import OUT as RECORDS
from native_residue import transitions
from native_saving_bounds import CUTOFF,DISCOUNT,ceil
from native_saving_cover import covered
from native_saving_states import expanded
from optimize import band_of,capacity

FILES = OUT/'native-grid-saving.zip'
DATA = OUT/'native-grid-saving.csv'


def records(path,count=160):
    with path.open(encoding='ascii',newline='') as f:
        result = {(row['level'],int(row['aligned_version'])):row for row in DictReader(f)}
    assert len(result)==count
    return result


def outside_grid(v,u,e,i,j,a,b):
    """Maximum gain outside the 715 residuals, using both capacity caps."""
    f,q = COVER[i,j],2*j
    return q*min(((b-a)*capacity(v,e)-f)//(q*b),((b-a)*capacity(u,e)-f)//(q*a))


def wide_bound(v,u,gain,limit):
    # Lower bounds on r and s from k>=1, a>=0 and h>=1.
    # Put s>=r-J, then maximize T and D at the minimum possible r.
    upper = -1
    for g in range(gain+4,limit+1,4):
        J = (g-12)//32
        for x in range(ceil(42157+27*g,16),min(capacity(v,'H'),capacity(u,'H')+g)+1):
            y = x-g
            for n in range(x%4,y//13+1,4):
                r = ceil(x-13*n+4,32)
                s = r-J
                if 562*x-840*g-3158*n+556*r-1680*s>=DISCOUNT:
                    upper = max(upper,5*y-2*x-10*s)
    return upper


def search(dest):
    local = list(table())
    raw = transitions(local,states=expanded())
    best,upper = {},{}
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'saving'
        run(['g++','-std=c++17','-O3',SOURCE,'-o',exe],check=True)
        for i,j,a,b,_ in BANDS:
            req = {(e,v):(lo,hi,capacity(dest[e,v],e))
                   for (e,v),(lo,hi,_) in queries(i,j)
                   if (e,v) in dest and band_of(dest[e,v])==j}
            for key,row in solve(exe,local,raw,i,j,req=req):
                e,v = key
                assert key not in best and row[0]>0
                best[key] = row
                upper[key] = max(row[0],outside_grid(v,dest[key],e,i,j,a,b))
    assert best.keys()==dest.keys()
    missing = {k:h for k,h in upper.items() if h>best[k][0]}
    assert missing=={('L',25):4454,('H',37):3472,('H',38):3852}
    for v,d in [(37,7513),(38,7528)]:
        key = 'H',v
        assert wide_bound(v,dest[key],best[key][0],upper[key])==d<CUTOFF==covered()
        print('At minimum grid H',v,'missed gains require D at most',d)
        # Every such plan lies in the 715-residual graph at any lead.
        upper[key] = best[key][0]
    return best,upper


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    prior = records(PRIOR)
    ref = records(RECORDS)
    assert all(row['attained_version']==row['version_floor'] for row in ref.values())
    dest = {k:int(row['attained_version']) for k,row in ref.items() if int(row['attained_version'])<k[1]}
    best,upper = search(dest)
    assert len(best)==102
    # Constraining the grid cannot increase the optimum.
    for k in upper:
        upper[k] = min(upper[k],int(prior[k]['ceiling']))
    gaps = []
    with DATA.open('w',encoding='ascii',newline='') as f,ZipFile(FILES,'w') as z:
        csv = writer(f)
        csv.writerow(('level','aligned_version','example_cells','aligned_bits','minimum_version',
                      'optimized_bits','saving','ceiling','exact','other_example_saving',
                      'comparison','example_key'))
        for key,u in dest.items():
            e,v = key
            row = best[key]
            n,x,t,y = example(e,v,row,z)
            assert t==u
            maximum = int(prior[key]['saving'])
            g,hi = x-y,upper[key]
            assert g<=maximum
            if g<maximum:
                assert int(prior[key]['optimized_version'])>u
            # If X minus a known gain already fits the minimum grid, every
            # maximizer fits it, even when its precise saving remains open.
            same = (int(prior[key]['ceiling'])==g or capacity(v,e)-g<=capacity(u,e))
            diff = hi<maximum
            assert not (same and diff)
            status = 'equal' if same else 'tradeoff' if diff else 'open'
            csv.writerow((e,v,n,x,u,y,g,hi,int(hi==g),maximum,status,f'{e}-{v}'))
            gaps.append((maximum-g,maximum-hi,int(prior[key]['ceiling'])-g,key,status))
        assert len(z.namelist())==510
    same = sum(t=='equal' for *_,t in gaps)
    different = sum(t=='tradeoff' for *_,t in gaps)
    assert all(upper[k]==best[k][0] for k in best)
    print('Matched 102 minimum grids and 204 images, 102 exact bit savings')
    print('Proven equal',same,'proven tradeoffs',different,'undecided',102-same-different)
    print('Most additional bits in unconstrained examples',max(gaps))
    assert sum(g>0 for g,*_ in gaps)==52 and (same,different)==(50,52)
    assert best['L',39][:3]==(11634,21819,10185)


if __name__=='__main__':
    verify()
