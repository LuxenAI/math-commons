"""Prove bit floors by disjoint windows of necessary starts.

Independent of the minimizing DP and its state transitions. Domain here is
Byte/Kanji/Hanzi text (no characters admitted by Alphanumeric).
"""
from collections import defaultdict
from functools import cache

from guess import agrees
from mappings import units,PLAIN,HANZI,SHARED,clean

ALPHANUMERIC='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'


@cache
def words(c,expanded,guess):
    table=defaultdict(set)
    def put(x,e,m):
        if x:
            table[x].add((e,m))
    u=units(c)
    if guess:
        put(u.get(guess),0,4)
    else:
        put(u.get(3),0,4)  # allow an initial Latin-1 prefix
        for e,x in u.items():
            put(x,e,4)
    if len(u.get(20,b''))==2:
        put(u[20],0 if guess else 20,8)
    if guess:
        put((PLAIN if expanded else HANZI).get(c),0,13)
    else:
        put(HANZI.get(c),29,13)
        if expanded:
            put(SHARED.get(c),30,13)
    return table


def factors(text,raw,expanded):
    if not text or any(not clean(c) or c in ALPHANUMERIC for c in text):
        raise ValueError('Cuts require clean Byte/Kanji/Hanzi-only text')
    for guess in ((0,3,26,20) if expanded else (0,3,26)):
        paths=[(0,None)]
        for i,c in enumerate(text):
            nxt=[]
            for p,path in paths:
                for x,labels in words(c,expanded,guess).items():
                    if raw.startswith(x,p) and len(raw)-p-len(x)>=len(text)-i-1:
                        nxt.append((p+len(x),(path,x,labels)))
            paths=nxt
            if not paths:
                break
        for end,path in paths:
            if end!=len(raw):
                continue
            chain=[]
            while path:
                path,x,labels=path
                chain.append((x,labels))
            yield guess,chain[::-1]


def forced_windows(labels,initial=None):
    """Each [a,b] must contain a start. Cut i lies just before symbol i."""
    left=0
    common=set() if initial is None else {initial}
    for i,row in enumerate(labels):
        common=common.intersection(row)
        if not common:
            yield left,i
            common=set(row)
            left=i+1


def obligations(chain,guess):
    eci=list(forced_windows([{e for e,m in row} for _,row in chain],0))
    # last[j] bounds how far left a single segment covering j may start.
    last=[]
    starts={}
    for i,(x,row) in enumerate(chain):
        starts={label:starts.get(label,i) for label in row}
        last.append(min(starts.values()))
    if guess in (3,20):
        # An invalid guessed Byte interval may still be part of a longer
        # valid one. Only discard positions if no such superinterval exists.
        reach=[len(chain)]*len(chain)
        for i in range(len(chain)):
            common=None
            data=b''
            for j in range(i,len(chain)):
                x,row=chain[j]
                common=row if common is None else common&row
                if not common:
                    break
                data+=x
                if common!={(0,4)} or agrees(data,-guess):
                    reach[j]=min(reach[j],i)
        earliest=len(chain)
        for j in reversed(range(len(chain))):
            earliest=min(earliest,reach[j])
            if earliest>j:
                return None
            last[j]=max(last[j],earliest)
    return eci,last


def bridge(chain,headers,eci,guess):
    """A window either has an interior start or pays for one common mode."""
    body=[min(8*len(x) if m==4 else 13 for e,m in row) for x,row in chain]
    min_head=[min(headers[m] for e,m in row) for x,row in chain]
    scores=[0]
    links=[]
    for j in range(len(chain)):
        best=scores[j]
        link=None
        debt={}
        opening=100
        for i in range(j,-1,-1):
            x,row=chain[i]
            debt={k:(8*len(x) if k[1]==4 else 13)-body[i]+debt.get(k,0)
                  for k in row if i==j or k in debt}
            if i!=j:
                opening=min(opening,min_head[i+1])
                value=min(opening,min(debt.values(),default=opening))
                if scores[i]+value>best:
                    best=scores[i]+value
                    link=(i,j,value)
                if value==opening:
                    break
        scores.append(best)
        links.append(link)
    bars=[]
    j=len(chain)-1
    while j>=0:
        if links[j]:
            bars.append(links[j])
            j=links[j][0]-1
        else:
            j-=1
    total=sum(body)+min_head[0]+scores[-1]+12*len(eci)
    return dict(bits=total,body=sum(body),eci=eci,headers=[(0,0,min_head[0])],
                bridges=bars[::-1],guess=guess)


def packing(chain,guess,band):
    windows=obligations(chain,guess)
    if windows is None:
        return
    eci,last=windows
    headers={4:(12,20,20)[band],8:12+2*band,13:16+2*band}
    candidates=[]
    for byte_bias in (False,True):
        body=[]
        starts=[]
        future={}
        for x,row in reversed(chain):
            costs={label:8*len(x) if label[1]==4 else 13 for label in row}
            charge=min(costs.values())
            # Borrow up to a whole segment header to pay extra body costs.
            # No start becomes negative, even if the segment runs as far
            # as its label is available. Truncating only reduces the debt.
            allowance={k:headers[k[1]]-future.get(k,0) for k in row}
            if byte_bias:
                charge=min(8*len(x),min(costs[k]+allowance[k] for k in row))
            future={k:future.get(k,0)+max(0,charge-costs[k]) for k in row}
            body.append(charge)
            starts.append(min(headers[k[1]]-future[k]+max(0,costs[k]-charge) for k in row))
        starts.reverse()
        # Each [last[j],j] is compulsory. Select disjoint windows with
        # maximum sum of their minimum start costs, including the first one.
        best=[0]
        links=[]
        for j,l in enumerate(last):
            take=best[l]+min(starts[l:j+1])
            links.append(l if take>best[-1] else None)
            best.append(max(take,best[-1]))
        charges=[]
        right=len(last)-1
        while right>=0:
            left=links[right]
            if left is None:
                right-=1
            else:
                charges.append((left,right,min(starts[left:right+1])))
                right=left-1
        assert sum(c for _,_,c in charges)==best[-1]
        total=sum(body)+12*len(eci)+best[-1]
        candidates.append(dict(bits=total,body=sum(body),eci=eci,headers=charges[::-1],guess=guess))
    if len(chain)<=64 or any((e,8) in row for _,row in chain for e,m in row):
        candidates.append(bridge(chain,headers,eci,guess))
    return max(candidates,key=lambda r:r['bits'])


def proofs(text,raw,expanded=True):
    rows=list(factors(text,raw,expanded))
    for band in range(3):
        witnesses=[v for g,path in rows if (v:=packing(path,g,band))]
        if not witnesses:
            raise ValueError('No complete factorization')
        yield min(witnesses,key=lambda v:v['bits'])
