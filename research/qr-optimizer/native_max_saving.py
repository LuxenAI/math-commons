"""Maximum unpadded bit reduction at each actual aligned QR version and level."""
from csv import writer
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from hanzi_bound import version
from native_exact import shortest
from native_limit import table
from native_max_saving_audit import EXPANDED_DIGEST
from native_open_length import graph,OUT
from native_pair import cells
from native_residue import transitions
from native_saving_bounds import middle,wide,DISCOUNT
from native_saving_cover import covered
from native_saving_states import expanded
from native_strict_length import verify_input
from native_ties import BANDS
from optimize import capacity,band_of

SOURCE = Path(__file__).with_suffix('.cpp')
FILES = OUT/'native-max-saving.zip'
DATA = OUT/'native-max-saving.csv'
LEVELS = 'LMQH'
LIMIT = 23648
COVER = {(1,1):63663,(2,1):7482,(2,2):42157}
# Ceilings from the 7,482 cutoff alone. The 7,533 run closes all three.
OPEN = {('L',25):4452,('H',38):3852,('H',40):4484}


def outside(v,e,i,j,a,b):
    """Upper bound on gain if at least one shift leaves the covered graph."""
    f = COVER[i,j]
    q = 2*j
    x,y = capacity(v,e),capacity(26 if j==1 else 40,e)
    return q*min(((b-a)*x-f)//(q*b),((b-a)*y-f)//(q*a))


def queries(i,j):
    for e in LEVELS:
        for v in (range(10,27) if i==1 else range(27,41)):
            # At a width change the previous fit condition uses another price.
            # Relax that test here, then check actual versions on every example.
            lo = 1 if v in (10,27) else capacity(v-1,e)+1
            yield (e,v),(lo,capacity(v,e),capacity(26 if j==1 else 40,e))


def solve(exe,local,raw,i,j,*,req=None):
    net,ends = graph(local,raw,i,j)
    edges = [(u,v,x,y,c) for u,row in enumerate(net) for v,x,y,c in row]
    if req is None:
        req = dict(queries(i,j))
    src = f'{len(net)} {len(edges)} {len(ends)} {len(req)} {LIMIT}\n'
    src += ' '.join(map(str,ends))+'\n'
    src += ''.join(f'{lo} {hi} {cap}\n' for lo,hi,cap in req.values())
    src += ''.join(f'{u} {v} {x} {y}\n' for u,v,x,y,c in edges)
    body,paths = check_output([exe],input=src,text=True).split('Paths\n')
    digest = sha256(body.encode('ascii')).hexdigest()
    assert digest==EXPANDED_DIGEST[i,j]
    prices = [tuple(map(int,row.split())) for row in body.splitlines()]
    assert len(prices)==(21828 if i==1 else 21934)
    print('Widths',i,j,'exact aligned prices',len(prices),'SHA256',digest)
    for (key,(lo,hi,cap)),row in zip(req.items(),paths.splitlines(),strict=True):
        x,y,*ids = map(int,row.split())
        assert (x-y,x,y)==max(((a-b,a,b) for a,b in prices if lo<=a<=hi and b<=cap and a>b),
                               default=(0,0,0))
        assert (x-y)%(2*j)==0
        walk = []
        v = dx = dy = 0
        for index in reversed(ids):
            u,w,d,t,c = edges[index]
            assert v==u
            dx,dy,v = dx+d,dy+t,w
            walk.append(c)
        assert (dx,dy)==(x,y) and (v in ends if x else not ids)
        yield key,(x-y,x,y,j,walk)


def search():
    local = list(table())
    raw = transitions(local,states=expanded())
    assert sum(map(len,raw.values()))==1605
    best,upper = {},{}
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'saving'
        run(['g++','-std=c++17','-O3','-Wall','-Wextra',SOURCE,'-o',exe],check=True)
        for i,j,a,b,_ in BANDS:
            for key,res in solve(exe,local,raw,i,j):
                e,v = key
                upper[key] = max(upper.get(key,0),res[0],outside(v,e,i,j,a,b))
                if res[0] and (key not in best or res[:3]>best[key][:3]):
                    best[key] = res
    assert len(best)==105 and len(upper)==124
    gaps = {k:x for k,x in upper.items() if x>best.get(k,(0,))[0]}
    assert gaps=={**OPEN,('L',25):4454,('Q',21):900}
    assert middle(25,'L',4452)<COVER[2,1]
    upper['L',25] = 4452
    assert middle(21,'Q',best['Q',21][0])<COVER[2,1]
    upper['Q',21] = best['Q',21][0]
    # A missed gain needs a shift with D >= 7533 or lies in the graph.
    # Both arithmetic tests exclude the first case at any reader lead.
    cutoff = covered()
    assert middle(25,'L',best['L',25][0])<cutoff
    for v in (38,40):
        assert wide(v,'H',best['H',v][0],cutoff)<DISCOUNT
    for key in OPEN:
        upper[key] = best[key][0]
    return best,upper


def zero(e,v):
    # A single declared Kanji run attains every remaining start.
    n = (capacity(v,e)-24-2*band_of(v))//13
    text,raw = '漢'*n,b'\x8a\xbf'*n
    seq = list(cells(text,raw))
    for flag in (True,False):
        prices = [shortest(text,seq,w,aligned=flag).bits for w in range(3)]
        assert version(prices,e)==v
        assert prices==[13*n+24+2*w for w in range(3)]
    return n,prices[band_of(v)]


def example(e,v,row,z):
    g,x,y,j,walk = row
    text = ''.join(c for c,_,_,_ in walk)
    raw = b''.join(w for _,_,_,w in walk)
    seq = list(cells(text,raw))
    prev = shortest(text,seq,band_of(v-1),aligned=True).bits
    assert prev>capacity(v-1,e)
    u = next(w for w in range(10,41) if band_of(w)==j and capacity(w,e)>=y)
    assert u<=v
    actual = verify_input(e,v,u,walk,prev,y,z,strict=False)
    assert x==actual and g==actual-y
    return len(walk),x,u,y


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert LIMIT==capacity(40,'L')
    best,upper = search()
    maxima = []
    with DATA.open('w',encoding='ascii',newline='') as f,ZipFile(FILES,'w') as z:
        csv = writer(f)
        csv.writerow(('level','aligned_version','example_cells','aligned_bits',
                      'optimized_version','optimized_bits','saving','ceiling','exact','example_key'))
        for e in LEVELS:
            rows = []
            for v in range(1,41):
                key = e,v
                if key in best:
                    n,x,u,y = example(e,v,best[key],z)
                    stem = f'{e}-{v}'
                else:
                    n,x = zero(e,v)
                    u,y,stem = v,x,''
                g = x-y
                hi = upper.get(key,0)
                assert 0<=g==hi
                csv.writerow((e,v,n,x,u,y,g,hi,int(g==hi),stem))
                rows.append((g,v,n,x,u,y))
            maxima.append(max(rows))
            print('Level',e,'maximum found',max(rows),'ceiling',
                  max(upper.get((e,v),0) for v in range(1,41)),flush=True)
        assert len(z.namelist())==525
    assert maxima==[(12708,40,547,23647,26,10939),(9508,40,439,18667,28,9159),
                    (6340,40,319,13327,29,6987),(4476,40,250,10202,30,5726)]
    print('Checked 160 starts, 160 exact, 105 positive examples and 210 images')


if __name__=='__main__':
    verify()
