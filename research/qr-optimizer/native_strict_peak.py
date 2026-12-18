"""Sharp unpadded bit prices on the strict alphabet through completed lead two."""
from collections import defaultdict
from csv import writer
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo

from emit import render,stream
from hanzi_bound import version
from native_exact import shortest
from native_limit import table,viable
from native_pair import cells
from native_peak import route_peak
from native_tuned import follow
from optimize import band_of,capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'
# For X and Y widths, the coefficients a,b in aY-bX, cutoff, Y cap and
# expected initial potential. Every queried budget is checked against both caps.
WINDOWS = {(1,1):(191,143,189090,10000,136410),
           (2,1):(200,143,216000,10960,143951),
           (2,2):(25,19,30750,18500,17958)}
SAMPLES = {('L',28):9380,('M',29):7742,('Q',36):8770,
           ('H',38):7572,('L',40):18312,('L',30):10359}
K = ('漢',20,8,b'\x8a\xbf')
H = ('汉',29,13,b'\xba\xba')


def graph(path):
    rows = list(table())
    allowed = viable(rows)
    chars = {(m,w):c for p,c,r,t,e,m,w in rows if c}
    # Prefix in the high bits, then two queue positions, head first.
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in rows:
        z = chars[m,w]
        if 183 not in (z,t&65535,t>>16):
            rules[p,c].append((r,t,e,m,int.from_bytes(w,'big'),z))
    assert sum(map(len,rules.values()))==167358
    adj = {-1:[(177,15,13,0xa1b1,ord('”'))]}
    reachable = {-1}
    todo = [-1]
    rev = defaultdict(list)
    for u in todo:
        if u!=-1:
            tail = u>>16&65535
            adj[u] = []
            for r,t,e,m,w,c in rules[u>>32,u&65535]:
                if tail and t>65535:
                    continue
                v = (r<<32)|tail|(t<<(16 if tail else 0))
                if v in allowed:
                    adj[u].append((v,e,m,w,c))
        for v,*_ in adj[u]:
            rev[v].append(u)
            if v not in reachable:
                reachable.add(v)
                todo.append(v)
    live = {0}
    todo = [0]
    for v in todo:
        for u in rev[v]:
            if u not in live:
                live.add(u)
                todo.append(u)
    assert -1 in live and (len(reachable),len(live))==(45237,45083)
    labels = [(-1,0,0)]
    ids = {labels[0]:0}
    count = 0
    with path.open('w',encoding='ascii') as f:
        for i,(u,a,b) in enumerate(labels):
            for v,e,m,w,c in adj[u]:
                if v not in live:
                    continue
                key = v,e,m
                if key not in ids:
                    ids[key] = len(labels)
                    labels.append(key)
                print(i,ids[key],e,m,w,c,int(b!=m),int(a!=e),file=f)
                count += 1
    assert (len(labels),count)==(130521,378347)
    print('Strict viable residuals with source',len(live),'states',len(labels),'edges',count)


def shifted():
    result = {}
    with TemporaryDirectory() as folder:
        folder = Path(folder)
        data,exe = folder/'graph',folder/'peak'
        graph(data)
        run(['g++','-std=c++17','-O3',ROOT/'native_strict_peak.cpp','-o',exe],check=True)
        for key,(a,b,cutoff,cap,low) in WINDOWS.items():
            ax,ay = key
            queries = sorted({capacity(v-1,e)+1 for e in 'LMQH' for v in range(11,41)
                              if band_of(v-1)==ax})
            inp = ' '.join(map(str,(ax,ay,a,b,cutoff,cap,*queries)))+'\n'
            lines = iter(check_output([exe,data],input=inp,text=True).splitlines())
            bound,visits = map(int,next(lines).split())
            assert bound==low
            print('Bands',ax,ay,'bound',bound,'labels',visits,'thresholds',len(queries))
            result[key] = {}
            for x in queries:
                q,X,Y,n = map(int,next(lines).split())
                assert q==x
                if not n:
                    assert X==Y==0
                    continue
                assert x<=X and Y<=cap and a*Y-b*X<=cutoff
                walk = []
                for _ in range(n):
                    c,e,m,w = map(int,next(lines).split())
                    walk.append((chr(c),e,m,w.to_bytes(2,'big')))
                result[key][x] = Y,walk
            assert next(lines,None) is None
    return result


def narrow():
    # K and H force their aligned assignments. Track the last native
    # mode and whether the current Hanzi block is a singleton on 29.
    d = [{} for _ in range(1901)]
    d[0][0,False] = 0,[]
    for x,layer in enumerate(d):
        for (last,single),(y,path) in layer.items():
            for cell in (K,H):
                e = cell[1]
                change = e!=last
                rebate = change and e==29
                X = x+13+change*(24 if e==20 else 28)-rebate+(single and not change)
                Y = y+13+change*(26 if e==20 else 30)
                state = e,rebate
                if X<len(d) and (state not in d[X] or Y<d[X][state][0]):
                    d[X][state] = Y,path+[cell]
    return d


def aligned(x):
    # A run of n alternating singletons followed by repeats of the last.
    for r in range(1,x//39+1):
        for pair in ((K,H),(H,K)):
            delta = (1 if pair[0]==H else -1)*(r&1)
            d,rem = divmod(x-41*r-2*delta,13)
            if not rem and d>=0:
                rows = [pair[i%2] for i in range(r)]
                return rows+[rows[-1]]*d
    raise AssertionError(x)


def best(e,v,small,results):
    x = 1 if v==1 else capacity(v-1,e)+1
    if v<=10:
        price,walk = min((X if v<10 else Y,p) for X,layer in enumerate(small)
                         if X>=x for Y,p in layer.values())
        assert price<len(small)
        if v==10:
            assert 191*(price-1)-143*x<136410
        return price,walk
    ax = band_of(v-1)
    for ay in range(1,ax+1):
        key = ax,ay
        a,b,cutoff,cap,_ = WINDOWS[key]
        budget = capacity(min(v,26 if ay==1 else 40),e)
        price,walk = results[key].get(x,(budget+1,None))
        if v<=26 and price>=x:
            price,walk = x,aligned(x)
        limit = min(price-1,budget)
        assert limit<=cap and a*limit-b*x<=cutoff
        if price<=budget:
            return price,walk
    raise AssertionError((e,v))


def save(archive,name,contents):
    info = ZipInfo(name)
    info.compress_type = ZIP_DEFLATED
    archive.writestr(info,contents)


def check(e,v,y,rows,archive):
    text = ''.join(c for c,_,_,_ in rows)
    raw = b''.join(w for _,_,_,w in rows)
    data = list(cells(text,raw))
    assert '·' not in text and data==[(m,c,w) for c,_,m,w in rows]
    queue,peak = follow(rows)
    assert not queue and peak<=2
    stem = f'{e}-{v}'
    save(archive,stem+'.txt',text+'\n'+raw.hex()+'\n')
    results = []
    for flag,label in ((True,'aligned'),(False,'best')):
        plans = [shortest(text,data,b,aligned=flag) for b in range(3)]
        k = version([p.bits for p in plans],e)
        p = plans[band_of(k)]
        assert route_peak(text,raw,p)<=2 and len(stream(k,p.segments))==p.bits
        save(archive,f'{stem}-{label}.png',render(text,raw,e,k,p.segments))
        save(archive,f'{stem}-{label}.segments',
             ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in p.segments))
        results.append((k,p.bits))
    (old,X),(u,Y) = results
    assert (old,Y)==(v,y) and (v<=26 or u<v)
    if peak:
        plan = [(a,m,b''.join(t[3] for t in part))
                for (a,m),part in groupby(rows,key=lambda t:t[1:3])]
        assert u>=10 and len(stream(u,plan))==y
    if (e,v) in SAMPLES:
        assert y==SAMPLES[e,v]
        print(stem,'cells',len(rows),'aligned',X,'best version',u,'bits',Y,'peak',peak)
    return len(rows),X,u,y


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    small,results = narrow(),shifted()
    OUT.mkdir(exist_ok=True,parents=True)
    drops = count = 0
    with (OUT/'native-strict-peak.csv').open('w',encoding='ascii',newline='') as f, \
            ZipFile(OUT/'native-strict-peak.zip','w',compression=ZIP_DEFLATED) as z:
        csv = writer(f)
        csv.writerow(('level','aligned_version','cells','aligned_bits','minimum_version','minimum_bits'))
        for e in 'LMQH':
            for v in range(1,41):
                result = check(e,v,*best(e,v,small,results),z)
                drops += result[2]<v
                count += 1
                csv.writerow((e,v,*result))
    assert (count,drops)==(160,97)
    assert len(z.namelist())==800
    print('Verified 320 PNGs, 320 segment lists and 160 inputs')
    print('Sharp strict minima',count,'version improvements',drops)


if __name__=='__main__':
    verify()
