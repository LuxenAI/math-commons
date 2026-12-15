"""Lower bounds outside the optimizer's grammar for pinned ZXing readers.

Only the prescribed text and raw payload are used. See PROJECTION.md.
"""
from functools import cache,lru_cache
import json
from pathlib import Path
from subprocess import check_output

from source_eci import single

AN=b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
HEADER={1:(14,16,18),2:(13,15,17),4:(12,20,20),8:(12,14,16),13:(16,18,20)}
PRICE={1:(4,3,3),2:(6,5),4:(8,),8:(13,0),13:(13,0)}
NO_BYTE={2,25,30}
SET={2,3,*range(4,14),*range(15,19),*range(20,31)}
INF=10**9


@lru_cache(8)
def js(text,raw):
    arg=json.dumps(dict(text=text,hex=raw.hex())).encode()
    row=json.loads(check_output(['node',str(Path(__file__).with_name("js_floor.js"))],input=arg))
    assert set(row['assignments'])==SET|{0,1,170}
    assert row["rejected"]==[0,2,25,30]
    return row


@cache
def units(raw):
    # Obsolete aliases 0,1 and 170 project to 2,3 and 27 respectively.
    table={}
    for n in range(1,len(raw)+1):
        word=raw[:n]
        for e in SET:
            ch=single(e,word)
            if ch:
                table.setdefault(ch,[]).append((n,e))
    return table


def floor(text,raw,band):
    if not text or '\ufffd' in text:
        raise ValueError('Expected nonempty text free of U+FFFD')
    observed=js(text,raw)
    native=observed['native']

    @cache
    def advance(p,n,mode,phase,byte):
        # A physical QR segment boundary may bisect a C++ scalar. Conversely
        # one native pair is allowed to straddle two such scalars.
        row={(mode,phase):0}
        for i in range(p,p+n):
            nxt={}
            b=raw[i]
            legal=[]
            if byte:
                legal.append(4)
            if 48<=b<=57:
                legal.append(1)
            if b in AN:
                legal.append(2)
            if native[0][i]:
                legal.append(8)
            if native[1][i]:
                legal.append(13)
            for (last,r),cost in row.items():
                half=last in (8,13) and r==1
                for m in ((last,) if half else legal):
                    same=m==last
                    phase0=r if same else 0
                    # Two consecutive native pairs must emit consecutive
                    # JS text, even across a same-mode segment boundary.
                    if same and not phase0 and m in (8,13):
                        tab=native[int(m==13)]
                        if tab[i-2]+tab[i] not in text:continue
                    prices=PRICE[m]
                    v=cost+prices[phase0]+(0 if same else HEADER[m][band])
                    key=(m,(phase0+1)%len(prices))
                    nxt[key]=min(v,nxt.get(key,INF))
            row=nxt
        return row

    # ECI -1 is the Latin-1 prefix before the first explicit declaration.
    data={(0,-1,0,0):0}
    for i,c in enumerate(text):
        nxt={}
        for (p,prior,mode,r),cost in data.items():
            for n,e in units(raw[p:p+4]).get(c,()):
                if p+n>len(raw)-len(text)+i+1:
                    continue
                if prior==-1 and e==3:
                    e=-1
                switch=e!=prior
                if switch and mode in (8,13) and r:
                    continue
                options=advance(p,n,0 if switch else mode,0 if switch else r,e not in NO_BYTE)
                for (m,phase),price in options.items():
                    state=(p+n,e,m,phase)
                    nxt[state]=min(nxt.get(state,INF),cost+price+12*switch)
        data=nxt
        if not data:
            break
    explicit=min((v for (p,e,m,r),v in data.items()
                  if p==len(raw) and not (m in (8,13) and r)),default=INF)
    implicit=observed['implicit']
    return min(explicit,implicit[band] if implicit else INF)


def verify_points():
    from cases import hotel,cycle,section,START,END
    from explore import LABELS
    from replay import expect
    from optimize import capacity,first
    points=[(hotel(),'Q')]
    points.extend(((t,bytes.fromhex(h)),level) for level,t,h,b in LABELS)
    for level,n in END.items():
        points.extend((case,level) for case in (cycle(START[level]),cycle(n),cycle(n,1 if level=='M' else 3)))
        if level!='M':
            points.append((section((n+2-35)//6),level))
    for case,level in points:
        v,plan=first(*case,level)
        bits=[floor(*case,b) for b in range(3)]
        assert bits[int(v>=10)+int(v>=27)]==plan.bits
        assert all(bits[int(k>=10)+int(k>=27)]>capacity(k,level) for k in range(1,v))
        print(level,len(case[0]),bits,'tight at',v)
    assert len(points)==20


def verify_families():
    from cases import cycle,section
    from replay import expect
    count=0
    for n in range(32,594):
        for other,k in ([(False,k) for k in range(4)] if n<=592 else [])+(
                [(True,0)] if n>=35 and (n-35)%6==0 else []):
            case=section((n-35)//6) if other else cycle(n,k)
            for b in range(3):
                price=floor(*case,b)
                assert price==expect(n,k,other,b,True),(n,k,other,b,price)
                count+=1
        if n%50==0:
            print(n,count,flush=True)
    assert count==7014
    print('All pinned-reader projected floors match',count)


if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Run without -O')
    if '--all' in sys.argv:
        verify_families()
    else:
        verify_points()
