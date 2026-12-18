"""Fixed 11-scalar, 22-byte extension proof for the version 10-M witness."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from cuts import proofs
from larger import TMP, tables
from mappings import HANZI, SHARED, SINGLE, units
from optimize import HEADER, capacity, certify, offers, solve
from projection import floor
from v10_further import example

TEXT='ط·”ぁ惜”惜”±惜§'
RAW=bytes.fromhex('d8b7a1a4a1b1a4a1cfa7a1b1cfa7a1b1a1c0cfa7a1ec')
LEAD=bytes.fromhex('a1c0cfa7a1ec')
X,Z,Y=1457,1728,553
SINGLES={3,*SINGLE}


def prefix(expanded):
    roots=(-2,-3,-26,-20) if expanded else (-2,-3,-26)
    row={(0,e,0):0 for e in roots}
    paths={()}
    for c in TEXT:
        assert not c.isascii()
        nxt={}
        opts=offers(c,expanded)
        chains=set()
        for chain in paths:
            left=RAW[sum(map(len,chain)):]
            assert not any(len(x)>len(left) and x.startswith(left) for x in opts)
            chains.update(chain+(x,) for x in opts if left.startswith(x))
        paths=chains
        for (i,e,m),cost in row.items():
            for x,labels in opts.items():
                if not RAW.startswith(x,i):
                    continue
                for p,t in labels:
                    if p==-1 and e < -2:
                        p=e
                    elif (p<0 and p!=e) or (p>0 and e < -2):
                        continue
                    assert t in (4,8,13)
                    val=cost+12*(p!=e)+HEADER[t][0]*(p!=e or t!=m)+(13 if t!=4 else 8*len(x))
                    key=i+len(x),p,t
                    nxt[key]=min(nxt.get(key,10**6),val)
        row=nxt
    return row,paths


def fixed():
    assert (len(TEXT),len(RAW))==(11,22)
    assert (X,Z)==(capacity(9,'M')+1,capacity(10,'M'))
    assert (HEADER[4][:2],HEADER[8][:2],HEADER[13][:2])==((12,20),(12,14),(16,18))
    base,chains=prefix(False)
    assert base=={(16,28,4):344}
    expanded,_=prefix(True)
    assert expanded=={**base,(22,-26,13):174,(22,29,4):241,(22,29,13):226}
    chain,=chains
    assert b''.join(chain)+LEAD==RAW
    join=mask=h=0
    for c,x in zip(TEXT,chain):
        group=sum(1<<e for e,z in units(c).items() if z==x)
        assert group and not (len(x)==2 and group>>20&1)
        h+=HANZI.get(c)==x
        join+=bool(mask&group)
        mask=mask&group or group
    assert units(TEXT[0])[24]==chain[0] and chain[0]==b'\xd8'
    assert {p for p,x in units(TEXT[0]).items() if x==chain[0]}=={24}
    assert (join,h,mask)==(2,3,1<<28)
    assert 8*22+24*9==392 and 8*22+32*9-5*3==449
    assert 344+4*(Y-344)<X and 4*Y-8*((X+7)//8)<800
    assert (Y-226)*40<13*(X-392)
    cut=units(TEXT[0])[26]+SHARED[TEXT[1]]+TEXT[2:].encode('gb2312')
    assert cut==RAW and all(HANZI[c]==c.encode('gb2312') for c in TEXT[2:])
    assert 24+16+28+13+28+9*13==226
    print('Strict prefix',*[x.hex() for x in chain],'pending',LEAD.hex())
    print('Expanded prices',sorted(expanded.items()))


def counts(D):
    """D counts non-ASCII openings beyond the 226-bit prefix."""
    out=[]
    for h in range((Y-226-D)//13+1):
        room=Y-226-D-13*h
        for a in range(3*room//10+1):
            c=min(8*a,14+(10*a+2)//3,13+(11*a+1)//2)
            limit=(room-c)//8
            for t in range(limit+1):
                for b in range(max(1,(X-392-40*h-8*(t+a)+31)//32),limit-t+1):
                    G=392+40*h+32*b+8*(a+t)
                    N=22+2*h+b+t+a
                    E=6+h+t
                    assert N<256
                    for j in range((G-X)//24+1):
                        K=(G-X-24*j)//3+j+a
                        loss=max(0,8*a-16-(10*a+2)//3)
                        need=449+48*h+40*b+8*(t+a)-32*j-loss-Z
                        possible=[]
                        for d in range(1,E+1):
                            u=E-d
                            if 8*N+15*(3+u)+5*a<4*X-3*Z:
                                break
                            if 5*u+4*min(K,u)<need:
                                break
                            possible.append(d)
                        if possible:
                            out.append((h,b,t,j,a,K,need,max(possible)))
    return out


def profiles():
    assert not counts(48)
    one,two=counts(24),counts(36)
    assert (len(one),len(two))==(160,9)
    for rows,additional in [(one,False),(two,True)]:
        # If there is no singleton page, all singletons are halfwidth
        # words. In the first test only one group after 29 is possible.
        margin=min(b-2*t-d-j-1-(h if additional else 0)
                   for h,b,t,j,a,k,need,d in rows)
        assert margin>0
        print('Openings',36 if additional else 24,'profiles',len(rows),'halfwidth gap',margin)
    assert max(row[4] for row in two)==1
    cases=[v for v in two if v[2]]
    assert cases==[(2,31,2,0,0,7,73,1),(3,30,1,0,0,7,73,1),(5,27,1,0,0,2,49,3)]
    print('GB detours',cases)


def rules(path):
    native=set(HANZI.values())
    pg=defaultdict(lambda:defaultdict(set))
    starts=set()
    gb=set()
    with path.open() as data:
        for row in data:
            x,y,p,m,mask,dot=row.split()
            p,m,w=map(int,(p,m,mask))
            x,y=bytes.fromhex(x),bytes.fromhex(y)
            if not p:
                continue
            k=int(len(x)==2 and bool(w&(1<<20)))
            h=int(len(x)==2 and bool(w&(1<<29)) and (161<=x[0]<=164 or 176<=x[0]<=250))
            d=len(x)-1-k-h
            assert d>=0 and (not k or w==1<<20)
            for i in range(1,len(x)-len(y)+1):
                if x[i:i+len(y)]==y:
                    assert d>=1
            if m==4 and len(y)==1:
                starts.add(p)
                if p==20 and x!=y:
                    assert len(x)==3 and d==2
            if not (p==29 and m==4 or p in SINGLES and m==4):
                continue
            if p==29:
                gb.add((x,y))
                assert len(y)==2 and min(y)>=128
                assert (y in native)==(HANZI.get(y.decode('gb2312'))==y)
            else:
                assert min(y)>=128 and len(y)==1
                if len(x)>1 and x.endswith(y):
                    assert len(x)==2 and d==1
            if min(x)>=128:
                pg[p][x].add((y,w,k,h,d,y in native))
    assert starts==SINGLES|{20}
    assert set(pg)==SINGLES|{29}
    assert not any(len(x)<2 and y.endswith(x) for x,y in gb)
    seen={x[:-2] for x,y in gb if len(x)>2 and x.endswith(y)}
    todo=list(seen)
    while todo:
        r=todo.pop()
        assert min(r)>=128
        for x,y in gb:
            if len(x+r)>2 and (x+r).endswith(y):
                q=(x+r)[:-2]
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
    assert seen=={bytes([0xe4]),bytes([0xd1])} and LEAD not in seen
    return pg


def entries(pg):
    # Read either four or six 29 words, allowing free mode changes.
    level={(LEAD,1<<28,0,0,0,0)}
    result={}
    for n in range(1,7):
        out=set()
        for q,m,k,h,d,t in level:
            assert len(q)>=3
            for size in range(1,4):
                for y,w,dk,dh,dd,native in pg[29].get(q[:size],()):
                    if m&w or d+dd>2 or t+int(not native)>2:
                        continue
                    out.add((q[size:]+y,w,k+dk,h+dh,d+dd,t+int(not native)))
        level=out
        if n in (4,6):
            charges={}
            for q,m,k,h,d,t in level:
                if not t:
                    continue
                if n==4 and (d>0 or k>7):
                    continue
                if n==6 and (t>1 or k>2):
                    continue
                price=(73 if n==4 else 49)-9*k-5*h
                charges[q]=min(charges.get(q,9999),price)
            assert len(charges)==(37 if n==4 else 344)
            print(n,'29 words, states',len(level),'candidate queues',len(charges))
            for q,v in charges.items():
                result[q]=min(result.get(q,9999),v)
    assert len(result)==381
    return result


def active(edges):
    roots={x[0] for x,row in edges.items() for y,*_ in row if len(x)==2 and x[-1:]==y}
    used=roots.copy()
    while True:
        old=used.copy()
        for x,row in edges.items():
            if any(y[0] in used for y,*_ in row):
                used.update(x)
        if old==used:
            return roots,used


def bound(edges,roots,targets):
    single={i:{i} for i in range(128,256)}
    for x,row in edges.items():
        if len(x)==1:
            single[x[0]].update(y[0] for y,*_ in row)
    for k,closure in single.items():
        for row in single.values():
            if k in row:
                row.update(closure)
    pair,triple=defaultdict(list),defaultdict(list)
    for x,row in edges.items():
        for y,m,k,h,*_ in row:
            if len(x)==2:
                pair[x[0]].append((x[1],single[y[0]],9*k+5*h))
            if len(x)==3:
                assert not k and not h
                triple[x[0]].append((x[1],x[2],single[y[0]]))

    @lru_cache(None)
    def words(q):
        if len(q)==1:
            return dict.fromkeys(single[q[0]],0)
        out={}
        for i in range(1,len(q)):
            a=words(q[:i])
            if not a:
                continue
            b=words(q[i:])
            for x,w in a.items():
                for y,choices,c in pair.get(x,()):
                    if y in b:
                        price=w+b[y]+c
                        for r in choices:
                            if price>out.get(r,-1):
                                out[r]=price
                for y,z,choices in triple.get(x,()):
                    for j in range(i+1,len(q)):
                        left=words(q[i:j])
                        if y in left:
                            right=words(q[j:])
                            if z in right:
                                price=w+left[y]+right[z]
                                for r in choices:
                                    if price>out.get(r,-1):
                                        out[r]=price
        return out

    finite=[]
    for q,need in targets.items():
        maxv=max((v for i in range(len(q)) for b,v in words(q[i:]+q[:i]).items()
                  if b in roots),default=None)
        if maxv is not None:
            assert maxv<need
            finite.append(need-maxv)
    words.cache_clear()
    return len(finite),min(finite,default=None)


def check(pg):
    candidates=entries(pg)
    report={}
    for p in sorted(SINGLES):
        roots,used=active(pg[p])
        selected={q:v for q,v in candidates.items() if set(q)<=used}
        if selected:
            report[p]=(len(selected),*bound(pg[p],roots,selected))
    print('Page, candidates, finite parses, minimum shortfall',report)
    assert report=={7:(381,0,None),21:(30,0,None),22:(381,173,2),24:(32,0,None)}


def witness():
    text,raw=example('M')
    assert text.startswith(TEXT) and raw.startswith(RAW)
    x=solve(text,raw,0,False).bits
    v,b,_=certify(text,raw,'M',False)
    w,y,_=certify(text,raw,'M',True)
    assert (v,w,x,b.bits,y.bits)==(10,5,1459,1727,554)
    assert [p['bits'] for p in proofs(text,raw,False)][:2]==[x,b.bits]
    assert next(proofs(text,raw,True))['bits']==y.bits==floor(text,raw,0)
    print('Fixed-prefix witness 10-M to 5-M,',x,b.bits,y.bits,'cuts and both readers')


def verify():
    fixed()
    profiles()
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        path=Path(temp)/'rules'
        tables(path)
        check(rules(path))
    witness()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
