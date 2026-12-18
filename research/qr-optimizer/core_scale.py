"""Exact price as a function of length for the peak-two core. See CORE_SCALE.md."""
from collections import defaultdict
from csv import writer
from functools import lru_cache
from itertools import groupby
from pathlib import Path

from core_bits import END, MARK, Edges, decode, fee, key, mode
from core_floor import js
from core_peak import edges
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from queue_cost import read

OUT = Path(__file__).resolve().parent/'out'/'core-scale'
BASE = (1883,1994,2072)


def residual(band,r):
    if r<=2:
        return (0,8,10)[r]
    if band==0:
        return 12
    if r==3:
        return 18
    return 20 if r%2 else 16


def price(band,n):
    if n<64:
        raise ValueError('Peak two requires at least 64 scalars')
    r = n-64
    return BASE[band]+8*r+residual(band,r)


def packed_checks(g):
    # No viable queue consists exclusively of packed characters.
    # Also check the apparent exceptions when no complete lead is left.
    assert not set(g.sjis).intersection(AN)
    for c in AN:
        assert not g.words.get((26,c))
        assert all(m==2 and w==c.encode() for m,w in g.words.get((25,c),()))
    for c,rows in g.forward.items():
        for e,m,w,t,r in rows:
            if c in AN:
                assert e==25 and m==2 and r==w and not t
            elif all(x in AN for x in t):
                assert e==26 and r and not t
    ends = set()
    for (a,p),rows in g.empty.items():
        for c,e,m,w,t,r in rows:
            if a==25 and p!=b'\0':
                assert not t and r and c not in AN
            if t and all(x in AN for x in t):
                assert a==26 and len(t)==1 and not r
                ends.add((p,w,t))
    print('Dead singleton packed outputs from an empty queue',len(ends))


def improved(records,d,n,slack):
    if not records:
        return True
    if d>=records[0][0]+slack:
        return False
    for _,k in reversed(records):
        if k%2==n%2:
            return k<n
    return True


class Profile:
    def __init__(self,g,band):
        self.g = g
        self.h = {m:HEADER[m][band] for m in HEADER}
        self.slack = self.h[4]
        assert self.h[2]<=self.h[1]
        self.h[2] -= 6

    @lru_cache(16384)
    def moves(self,k,back):
        # A packed segment has just one character. Transfer six bits
        # from its header to its body before subtracting eight per word.
        result = set()
        for q,y,d in edges(self.g,k,back):
            size = (len(q)-q[1]-2)//2
            if size>2 or (size and all(c in AN for c in decode(q)[2])):
                continue
            cost = d-8+6*(y%16==2)
            assert cost>=0
            result.add((q,size==2,y,cost))
        return tuple(sorted(result))

    @lru_cache(4096)
    def repeat(self,k,x):
        _,p,q = decode(k)
        return bool(q) and not p and all((x,8) in self.g.rotations(c) for c in q)

    def sweep(self,start,limit,back=False):
        rows = [[{},{}] for _ in range(limit+1)]
        for c,m,d,n in start:
            rows[d][n%2][m.to_bytes(2,'little')+b'\0'+key(0,b'',c)] = n
        h,slack = self.h,self.slack
        history = {}
        best = {}
        for d,(even,odd) in enumerate(rows):
            # A zero-cost edge can return to this price with a new parity.
            while even or odd:
                z,n = (even if even else odd).popitem()
                k = z[2:]
                x = int.from_bytes(z[:2],'little')
                if k in best and d>=best[k]+12+h.get(x%16,0)+slack:
                    continue
                prev = history.get(z)
                if not improved(prev,d,n,slack):
                    continue
                if x%16==4 and self.repeat(k[1:],x):
                    n = 60+n%2
                if prev:
                    if prev[-1][0]==d and prev[-1][1]%2==n%2:
                        prev[-1] = (d,n)
                    else:
                        prev.append((d,n))
                else:
                    history[z] = [(d,n)]
                best.setdefault(k,d)
                nxt = min(n+1,60+(n+1)%2)
                for q,peak,y,pay in self.moves(k[1:],back):
                    value = d+fee(h,x,y)+pay
                    if value>limit:
                        continue
                    t = (b'\1' if k[0] or peak else b'\0')+q
                    if t in best and value>=best[t]+12+h[y%16]+slack:
                        continue
                    w = y.to_bytes(2,'little')+t
                    if improved(history.get(w),value,nxt,slack):
                        dest = rows[value][nxt%2]
                        dest[w] = max(dest.get(w,-1),nxt)
        print('Reverse' if back else 'Forward','budget',limit,'states',len(history),flush=True)
        self.moves.cache_clear()
        self.repeat.cache_clear()
        return history,best

    def approach(self,base):
        rows,_ = self.sweep([('±',mode(15,13),17+self.h[13],1)],429)
        end = key(0,b'','∥')
        found = [(k[2],d,n) for k,records in rows.items() if k[3:]==end for d,n in records]
        assert min(d for flag,d,n in found)==base
        assert not any(flag for flag,d,n in found)
        assert all(n==8 for flag,d,n in found if d<base+self.slack)
        print('Approach minimum',base,'no earlier peak through 429')

    def suffix(self,base,left):
        h = self.h
        largest = 12+max(h[4]+16,h[8]+5,h[13]+5,h[2]+1)
        right = base+self.slack+largest-2-left
        end = [(c,mode(26,8 if c=='豈' else 13),27+h[8]+h[13]*(1+(c=='姣')),3)
               for c in END]
        backward,r = self.sweep(end,right,True)
        self.g.graph.suffix.cache_clear()
        self.g.invert.cache_clear()
        forward,l = self.sweep([('‖',0,0,0)],left)
        meet = {k[1:] for k in r if b'\0'+k[1:] in l or b'\1'+k[1:] in l}
        hits = defaultdict(list)
        for z,records in forward.items():
            if z[3:] in meet:
                x = int.from_bytes(z[:2],'little')
                for d,n in records:
                    hits[z[3:]].append((d,n,x,z[2]))
        values = []
        for z,records in backward.items():
            if z[3:] not in hits:
                continue
            y = int.from_bytes(z[:2],'little')
            for d,n in records:
                for v,k,x,peak in hits[z[3:]]:
                    merge = 12*((x>>4)==(y>>4))+h.get(x%16,0)*(x==y)
                    values.append((bool(peak or z[2]),d+v-merge,n+k))
        normal = min(d for peak,d,n in values if not peak)
        flagged = [(d,n) for peak,d,n in values if peak]
        assert min(d for d,n in flagged)==base
        print('Suffix minima without and with peak',normal,base)
        profile = [min([self.slack]+[d-base for d,n in flagged if n>=j and (n-j)%2==0])
                   for j in range(55,61)]
        return normal,profile


def lower(g,band):
    s = Profile(g,band)
    a = (124,130,136)[band]
    marker = 4+min(s.h[8]+13,s.h[4]+16)
    b = (1218,1321,1391)[band]
    assert a+marker+b==BASE[band]-8*64
    print('Band',band,'discounted approach, marker and suffix',a,marker,b,flush=True)
    s.approach(a)
    normal,profile = s.suffix(b,(615,665,695)[band])
    assert 430+normal>=a+b+s.slack
    assert profile==[residual(band,r) for r in range(6)],profile
    print('Surcharges, additions 0 to 5 then by parity',profile,flush=True)


@lru_cache(3)
def base_path(band):
    template = Path('core_gap.txt').read_text(encoding='utf8').splitlines()
    rows = [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (r.split() for r in template)]
    rows[30] = rows[28]
    rows[28] = ('●',28,4,b'\xa1\xb4')
    if band==0:
        rows[44] = ('′',26,4,'′'.encode())
    assert len(rows)==64 and rows[8]==MARK
    return tuple(rows)


def construct(band,n,byte=False):
    if band not in (0,1,2) or n<64 or n-64>=(1<<(8 if band==0 else 16)):
        raise ValueError('Length outside the construction range')
    r = n-64
    rows = list(base_path(band))
    if byte:
        rows[8] = ('∥',20,4,b'\x81a')
    if r==1 or (r==3 and band):
        rows.insert(55,('襍',20,4,b'\xe8\xb5'))
    if r==2 or (r==3 and band):
        rows[43:43] = [('模',20,8,b'\x96\xcd'),('′',20,8,b'\x81\x8c')]
    if (r>=3 and band==0) or (r>=5 and r%2):
        rows[1:1] = [('±',15,4,b'\xb1')]*r
    if r>=4 and not r%2 and band:
        rows[20:21] = [('÷',3,4,b'\xf7')]+[('§',3,4,b'\xa7'),('÷',3,4,b'\xf7')]*(r//2)
    assert len(rows)==n
    return rows


def plan(rows):
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    segs = [(e,m,b''.join(row[-1] for row in group))
            for (e,m),group in groupby(rows,key=lambda x:x[1:3])]
    return text,raw,segs


def check(rows):
    text,raw,segs = plan(rows)
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segs]))==text
    pos = done = peak = 0
    marked = False
    for e,group in groupby(rows,key=lambda x:x[1]):
        block = list(group)
        if len(block)==1 and e==20 and block[0][3]==MARK[3] and done==pos+1:
            assert text[pos:pos+2]=='∥‖'
            marked = True
        p = b''
        old = done
        for c,_,m,w in block:
            t,p = read(e,p,w)
            assert text.startswith(t,done)
            done += len(t)
            pos += 1
            assert done>=pos and (p or done>pos or pos==len(text))
            peak = max(peak,done-pos)
        assert not p and whole(e,b''.join(row[-1] for row in block))==text[old:done]
    assert marked and peak==2 and done==len(text)
    return text,raw,segs


def version_band(v):
    return int(v>=10)+int(v>=27)


def maximum(v,level):
    b = version_band(v)
    c = capacity(v,level)
    if c<BASE[b]:
        return None
    n = 64
    while price(b,n+1)<=c:
        n += 1
    return n


def table():
    count = 0
    with (OUT/'capacity.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['version','level','capacity_bits','max_scalars','bits','spare_bits',
                        'next_minimum_bits','witness_bytes'])
        for v in range(1,41):
            b = version_band(v)
            for level in 'LMQH':
                c = capacity(v,level)
                n = maximum(v,level)
                if n is None:
                    sheet.writerow([v,level,c,'','','',BASE[b],''])
                    continue
                rows = construct(b,n)
                text,raw,segs = plan(rows)
                bits = len(stream(v,segs))
                assert bits==price(b,n)<=c<price(b,n+1)
                count += 1
                sheet.writerow([v,level,c,n,bits,c-bits,price(b,n+1),len(raw)])
    print('Capacity pairs',160,'attained prices serialized',count,'too small',160-count)


def save(stem,v,level,rows):
    text,raw,segs = check(rows)
    bits = len(stream(v,segs))
    png = render(text,raw,level,v,segs)
    (OUT/f'{stem}.png').write_bytes(png)
    (OUT/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (OUT/f'{stem}-segments.txt').write_text(
        ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
    return (text,raw),bits


def examples():
    for n in range(64,70):
        result = []
        for b,v in enumerate((9,10,27)):
            rows = construct(b,n)
            bits = len(stream(v,plan(rows)[2]))
            assert bits==price(b,n)
            if n>=66:
                save(f'{n}-band{b}',v if b else 11,'L',rows)
            result.append(bits)
        print(n,'scalars, prices',result)

    for level,n in zip('LMQH',(2758,2136,1468,1078),strict=True):
        assert maximum(40,level)==n
        _,bits = save(f'40-{level}',40,level,construct(2,n))
        assert bits==price(2,n)==capacity(40,level)-8
        assert price(2,n+1)==capacity(40,level)+4
        print('40',level,'maximum',n,'bits',bits,'next minimum',price(2,n+1),'verified')

    kanji,k = save('66-kanji',16,'H',construct(1,66))
    byte,b = save('66-byte',17,'H',construct(1,66,True))
    assert kanji==byte and (k,b)==(2020,2029)
    for use_byte,want in ((False,16),(True,17)):
        v = next(i for i in range(1,41) if capacity(i,'H')>=
                 price(version_band(i),66)+use_byte*(3,9,7)[version_band(i)])
        assert v==want
    print('Same 66 scalars and',len(kanji[1]),'bytes, H at',b,'and',k,'bits, verified 17 and 16')


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    g = Edges()
    packed_checks(g.graph)
    for band in range(3):
        lower(g,band)
    table()
    examples()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
