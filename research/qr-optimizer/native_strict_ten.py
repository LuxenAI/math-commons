"""Strict QR lower bounds through ten equal-mode adjacencies at completed lead three."""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader,writer
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_strict_repeats import ROOT,OUT,strict,cover,graph
from optimize import capacity

PRICES = OUT/'native-strict-ten.txt'
BOUNDS = OUT/'native-strict-ten.csv'
DIGEST = '0c39c4cc57194346c3d5176849e7c45785bb0c04919cf947baab023b8c92aec6'


def compute(rows,allowed):
    size,end,edges = graph(rows,allowed)
    limit = capacity(40,'L')//13
    print('Graph',size,'edges',len(edges),'length limit',limit,flush=True)
    with TemporaryDirectory() as tmp:
        exe,data = Path(tmp)/'strict',Path(tmp)/'graph'
        with data.open('w',encoding='ascii') as f:
            print(size,end,limit,file=f)
            for u,v,repeat,w,_ in edges:
                print(u,v,repeat,w,file=f)
        del edges
        run(['g++','-std=c++17','-O3',ROOT/'native_strict_ten.cpp','-o',exe],check=True)
        with data.open('rb') as f:
            return check_output([exe],stdin=f)
def validate(data):
    assert sha256(data).hexdigest()==DIGEST
    rows = [tuple(map(int,line.split())) for line in data.splitlines()]
    assert len(rows)==2481
    prices = {(n,d):(m,w) for n,d,m,w in rows}
    assert len(prices)==len(rows)
    assert {d for _,d in prices}=={8,9,10}
    # Report the first exception to the affine formulas past the initial case.
    for d,lo,mid,wide in ((9,92,560,550),(10,91,523,511)):
        assert [n for n,j in prices if j==d]==list(range(lo,1820,2))
        assert prices[lo,d]==((3516,3692) if d==9 else (3447,3619))
        deviations = []
        for n in range(lo+2,1820,2):
            m,w = prices[n,d]
            correction = 6*((n-lo)%4==0)
            if (m,w)!=(32*n+mid+correction,34*n+wide+correction):
                assert m>capacity(26,'L') and w>capacity(40,'L')
                deviations.append(n)
        assert min(deviations)==lo+692
        print('Repeats',d,'minimum length',lo,'first later departure',min(deviations))
    return prices


def profiles(prices,limit,cap=10):
    """Rows (length, repeats, Hanzi minus Kanji runs, minimum M, minimum W)."""
    # A boundary value of zero is the endpoint of the shift itself,
    # 1 a Hanzi exterior and 2 a Kanji exterior. Add cells on either side.
    layer = {}
    for n in range(1,limit+1):
        for d in range(8,cap+1):
            if (n,d) in prices:
                layer[d,0,0] = prices[n,d]
        following = {}
        best = {}
        for (d,a,b),(m,w) in layer.items():
            delta = 1-(a==2)-(b==2)
            middle,wide = best.get((d,delta),(10**9,10**9))
            best[d,delta] = min(m,middle),min(w,wide)
            for last,other in ((a,b),(b,a)):
                for new in (1,2):
                    repeats = d+((last or 1)==new)
                    if repeats>cap:
                        continue
                    # Reversing the order of the two exterior labels in the
                    # key preserves all future prices. The shift stays fixed.
                    state = repeats,min(new,other),max(new,other)
                    x,y = following.get(state,(10**9,10**9))
                    mm,ww = (13,13) if new==last else (43,45) if new==1 else (39,41)
                    following[state] = min(x,m+mm),min(y,w+ww)
        for (d,delta),(m,w) in sorted(best.items()):
            assert (n-d-delta)%2==0 and 13*n<=m<=w
            yield n,d,delta,m,w
        layer = following


def aligned(n,d,delta,v):
    a = 43 if v>=27 else 41
    return a*n-(a-13)*d+2*delta


def compare(items,cap=10):
    with (OUT/'native-strict-length.csv').open(encoding='ascii') as f:
        starts = list(DictReader(f))
    assert len(starts)==97
    results = []
    for row in starts:
        e = row['level']
        v,u,k,p = (int(row[key]) for key in ('aligned_version','minimum_version',
                                            'minimum_cells','minimum_bits_at_minimum_cells'))
        x,y = capacity(v-1,e)+1,capacity(u,e)
        a = 43 if v>=28 else 41
        outside = (x+(cap+1)*(a-13)-2+a-1)//a
        trials = [(n,w if u>=27 else m,d)
                  for n,d,t,m,w in items if n<=k and aligned(n,d,t,v-1)>=x]
        top = min(((n,b) for n,b,d in trials if b<=y),default=(k+1,0))
        lo = min(top[0],outside)
        assert lo<=k
        if lo==k and k<outside:
            assert top==(k,p)
        miss = min((b-y for n,b,d in trials if n<k),default=None)
        results.append((e,v,u,k,lo,p,k<outside,miss))
    return results



def grid(items):
    # A shift under these restrictions needs at least 91 cells. Even granting three bits of
    # narrow discount per cell cannot get one into version nine.
    assert all(m-3*n>capacity(9,'L') for n,d,t,m,w in items)
    trials = []
    for e in 'LMQH':
        for v in range(12,41):
            x = capacity(v-1,e)+1
            lower = [min(row[i] for row in items if aligned(*row[:3],v-1)>=x)
                     for i in (3,4)]
            for u in range(10,v):
                y = lower[u>=27]
                if y<=capacity(u,e):
                    trials.append((1-Fraction((17+4*u)**2,(17+4*v)**2),v-u,e,v,u,y))
                    break
    peak = max(row[0] for row in trials)
    assert max(row[1] for row in trials)==4 and peak==Fraction(4000,17689)
    winners = sorted(row[2:] for row in trials if row[0]==peak)
    assert winners==[('L',29,25,9880),('M',29,25,7851)]
    print('Maximum area saving',peak,'maximum drop',4,'at peak',winners)


def verify(replay=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    if replay:
        data = PRICES.read_bytes()
    else:
        rows = list(strict())
        data = compute(rows,cover(rows,ten=True))
    prices = validate(data)
    print('Isolated prices',len(prices),'SHA256',DIGEST)
    items = list(profiles(prices,capacity(40,'L')//13))
    assert len(items)==7438
    print('Profiles with exterior',len(items))
    grid(items)
    results = compare(items)
    with BOUNDS.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('level','aligned_version','destination','achieved_length',
                      'length_floor_lead_three','bits_at_achieved_length',
                      'joint_at_lead_three','shorter_miss_through_ten_repeats'))
        for e,v,u,n,lo,bits,exact,miss in results:
            assert miss is None or miss>0
            out.writerow((e,v,u,n,lo,bits,int(exact),miss))
    gaps = Counter(n-lo for e,v,u,n,lo,*_ in results)
    assert gaps=={0:70,1:5,2:4,3:5,4:5,5:4,6:4}
    joint = sum(r[6] for r in results)
    assert joint==65
    print('Exact lengths',gaps[0],'with exact bit counts',joint,'largest length gap',max(gaps))
    print('Table SHA256',sha256(BOUNDS.read_bytes()).hexdigest())
    if not replay:
        PRICES.write_bytes(data)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--replay',action='store_true',help='Reuse the checked isolated price table')
    verify(**vars(parser.parse_args()))
