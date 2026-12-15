"""Scalar/byte shortest paths, with a relaxation for guessed byte segments.

A finite lower bound becomes an optimality certificate once render() succeeds.
"""
import argparse
from dataclasses import dataclass
from functools import cache, lru_cache
from pathlib import Path

from guess import agrees,admissible
from mappings import clean,units,HANZI,PLAIN,SHARED

AN='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
HEADER={1:(14,16,18),2:(13,15,17),4:(12,20,20),8:(12,14,16),13:(16,18,20)}
PACK={1:(4,3,3),2:(6,5),8:(13,),13:(13,)}


@dataclass(frozen=True)
class Plan:
    bits: int
    segments: tuple


def band_of(v):
    if not 1<=v<=40:
        raise ValueError('Version outside Model 2')
    return int(v>=10)+int(v>=27)


@cache
def capacity(v,level):
    from qrcode import base,constants
    band_of(v)
    ec=getattr(constants,'ERROR_CORRECT_'+level)
    return 8*sum(b.data_count for b in base.rs_blocks(v,ec))


@cache
def offers(c,expanded):
    """Negative assignments model a common implicit byte charset.

    -2 allows the Latin-1 prefix before an explicit ECI. The guesses are
    relaxed. No plan relying on one is claimed feasible without reader replay.
    """
    u=units(c)
    by_word={}
    def add(e,m,x):
        if x:
            by_word.setdefault(x,[]).append((e,m))
    for e,x in u.items():
        add(e,4,x)
    for e in ((3,26,20) if expanded else (3,26)):
        add(-e,4,u.get(e))
    add(-2,4,u.get(3))
    if (x:=u.get(20)) and len(x)==2:
        add(20,8,x)
        add(-1,8,x)
    add(29,13,HANZI.get(c))
    add(-1,13,(PLAIN if expanded else HANZI).get(c))
    if expanded:
        add(30,13,SHARED.get(c))
    if c in AN:
        add(0,2,c.encode())
        if c in AN[:10]:
            add(0,1,c.encode())
    return by_word


def pack(mode,phase,n):
    if mode==4:
        return 8*n,0
    cost=PACK[mode]
    return cost[phase],(phase+1)%len(cost)


def solve(text,raw,band,expanded=True):
    """Return a lower bound and a minimizing relaxed path, or None.

    Count widths need no additional state at a feasible version. In each
    band, even the largest capacity cannot hold a segment at first overflow.
    """
    if not text or not isinstance(raw,bytes) or not all(map(clean,text)):
        raise ValueError('Expected nonempty clean Unicode and raw bytes')
    if band not in range(3):
        raise ValueError
    roots=(-2,-3,-26,-20) if expanded else (-2,-3,-26)
    result=_paths(text,raw,band,expanded,roots,False)
    if result and not admissible(*result[:2]):
        result=_paths(text,raw,band,expanded,roots,True)
    if result:
        codec,segments,cost=result
        return Plan(cost,segments)


def switches(leaders,key,prev,cost):
    """Undominated changed assignments for one source in iteration order.

    Return None for all, zero for none, or a single positive assignment.
    Keep the two lowest prior prices on distinct pages at these cursors.
    An unchanged page is always considered separately. See SWITCHES.md.
    """
    front=leaders.get(key)
    if front is None:
        leaders[key]=(prev,cost,None)
        return None
    page,low,other=front
    if cost<low:
        leaders[key]=(prev,cost,other if prev==page else low)
        return None
    if prev!=page and (other is None or cost<other):
        leaders[key]=(page,low,cost)
        return page if page>0 else 0
    return 0


@lru_cache(maxsize=2048)
def reduced_offers(c,expanded,prev,extra):
    """Only positive declarations are subject to the switch test."""
    return {w:tuple((e,m) for e,m in labels if e<=0 or e==prev or e==extra)
            for w,labels in offers(c,expanded).items()}


def _paths(text,raw,band,expanded,roots,refine):
    # Relaxed keys need only offset, assignment, mode and packing phase.
    # On failure keep the open guessed interval and all implicit Byte data.
    row={(0,e,0,0,0,b''):(0,None) for e in roots}
    for i,c in enumerate(text):
        nxt={}
        all_options=offers(c,expanded)
        leaders={}
        limit=len(raw)-len(text)+i+1
        for (p,prev,last,r,start,history),(cost,link) in row.items():
            options=all_options
            if not refine and c.isascii():
                extra=switches(leaders,p,prev,cost) if prev>=-2 else 0
                if extra is not None:
                    options=reduced_offers(c,expanded,prev,extra)
            for x,choices in options.items():
                end=p+len(x)
                if end>limit or not raw.startswith(x,p):
                    continue
                for e,mode in choices:
                    if e==0 or (e==-1 and prev<-2):
                        e=prev
                    elif e<0 and e!=prev:
                        continue
                    elif e>0 and prev<-2:
                        continue
                    switch=e!=prev
                    opening=switch or mode!=last
                    guessed=prev in (-2,-3,-20)
                    split=refine and guessed and not opening and mode==4
                    for new in ((False,True) if split else (opening,)):
                        if new and mode==4 and c=='\ufeff' and abs(e)==26:
                            continue
                        if refine and guessed and new and last==4 and not agrees(raw[start:p],min(prev,-3)):
                            continue
                        price,phase=pack(mode,0 if new else r,len(x))
                        total=cost+price+12*switch+HEADER[mode][band]*new
                        interval=(p if new else start) if refine and e in (-2,-3,-20) and mode==4 else 0
                        group=history
                        if refine and e in (-3,-20) and mode==4:
                            group+=x
                        state=(end,e,mode,phase,interval,group)
                        if state not in nxt or total<nxt[state][0]:
                            node=(link,p,max(e,0),mode) if new else link
                            nxt[state]=(total,node)
        if not nxt:
            return
        row=nxt
    finals=[]
    for (end,e,mode,_,start,group),(bits,link) in row.items():
        if end!=len(raw) or e==-2:
            continue
        if refine and e in (-20,-3):
            if mode==4 and not agrees(raw[start:end],e) or not agrees(group,e):
                continue
        finals.append((bits,e,link))
    if not finals:
        return
    bits,codec,link=min(finals,key=lambda t:t[0])
    segs=[]
    end=len(raw)
    while link:
        link,start,e,mode=link
        segs.append((e,mode,raw[start:end]))
        end=start
    return codec,tuple(reversed(segs)),bits


def first(text,raw,level,expanded=True):
    for band,(lo,hi) in enumerate(((1,9),(10,26),(27,40))):
        plan=solve(text,raw,band,expanded)
        if plan is None:
            return
        for v in range(lo,hi+1):
            if plan.bits<=capacity(v,level):
                return v,plan


def certify(text,raw,level,expanded=True):
    """Only return success if the lower bound is attained on both readers."""
    import emit
    result=first(text,raw,level,expanded)
    if not result:
        raise ValueError('No fitting path in this grammar')
    v,plan=result
    if len(emit.stream(v,plan.segments))!=plan.bits:
        raise ArithmeticError('Price mismatch')
    png=emit.render(text,raw,level,v,plan.segments)
    return v,plan,png


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('text')
    p.add_argument('hex',help='Prescribed bytes as hexadecimal')
    p.add_argument('png',type=Path)
    p.add_argument('--level',choices=list('LMQH'),default='Q')
    p.add_argument('--base',action='store_true')
    args=p.parse_args()
    v,plan,png=certify(args.text,bytes.fromhex(args.hex),args.level,not args.base)
    args.png.write_bytes(png)
    print(f'{plan.bits} bits, version {v}-{args.level}, {17+4*v} modules per side')
    for e,m,x in plan.segments:
        print(f'  ECI {e or "implicit"} mode {m}  {x.hex()}')
