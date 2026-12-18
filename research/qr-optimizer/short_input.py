"""Smallest text and byte counts for paired gains. See SHORTEST.md."""
from functools import cache
from pathlib import Path
from subprocess import run

from block_floor import catalogue
import earliest
from earliest_dp import END, INF, START, copy, graph
from joint_floor import whole
import multi_lead
from optimize import HEADER, band_of, capacity, offers
from projection import SET

ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'short-input'
OUT = ROOT/'out'/'short-input'
LIMITS = (('scalars',44,17,27,33),('bytes',85,32,54,63))
# Limit, optional second limit on bytes, excluded levels, aligned upper bounds.
EXCLUSIONS = {
    'scalars': ((42,None,'LMQH',1373,1520),(43,None,'Q',1461,1622),
                (43,86,'M',1456,1614),(44,None,'L',1546,1720)),
    'bytes': ((81,None,'LMQH',1417,1576),(82,None,'MQ',1449,1616),
              (85,None,'L',1549,1736))}

WIN = (
    '”±±÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
    'a1b1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4dbd6'
    'b3adc5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b69a7ccdd5baaabaaae4f0d1c2'
    'e6af94e4baa5',
    (1424,1582,1622),(1378,1532,1582),(('H',15,14),))


WINS = (
    (45,86,(
        '”±±÷÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯邯漯漯崖豈比亥',
        'a1b1b1a1c0f7a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4db'
        'd69486c5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b69a7ccdd5cdd5baaae6bcaf'
        'e4f0d1c2e6af94e4baa5',
        (1554,1729,1775),(1487,1655,1711),(('L',9,8),))),
    (43,87,(
        '”±÷≤●●♂♂｡癸聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
        'a1b1a1c0a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce99e9ce8dfcddea95bc0a4c0a4'
        'dbd6e999aac5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fae8bab2b6e3b6e3b69a7ccdd5baaae6bc'
        'afe4f0d1c2e6af94e4baa5',
        (1461,1618,1658),(1454,1608,1658),(('M',10,9),))),
    (44,83,(
        '”±±÷÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯漯崖豈比亥',
        'a1b1b1a1c0f7a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4db'
        'd6b3adc5e3c5f4e4e7d1f5b69a96e6eee6eeb8fab8fab6e3b6e3b69a7ccdd5baaabaaae4f0d1'
        'c2e6af94e4baa5',
        (1477,1634,1680),(1444,1596,1652),(('M',10,9),))),
    (44,83,(
        '”±±÷÷≤●●♂♂｡癸聖邹梨鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝嘶驼邯漯崖崖豈比亥',
        'a1b1b1a1c0f7a1c2a1dca1b4a1f1a1f1a1e1a1e1a190b9d7de979ce8dfcddea95bc0a4c0a4db'
        'd6b3adc5e3c5f4e4f4e4f5b69a96e6eeb8f2b8fab8fab6e3b6e3b69a7ccdd5baaae4f0b156d1'
        'c2e6af94e4baa5',
        (1482,1652,1694),(1478,1644,1694),(('Q',13,12),))),
    (43,82,WIN))


def multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    binary = TMP/'crossing'
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    for metric,cap,left,right,_ in LIMITS:
        peak = 1 if metric=='scalars' else 2
        assert cap<=left+right+1-peak and left>=peak and right>=3*peak
        run([binary,str(left),str(right),metric,TMP],check=True)
        print(metric,'through',cap,'multi-lead excluded',flush=True)


def bounds(metric,cap,band,network):
    first,edges,tail = network
    y = 25+HEADER[13][band]
    x,h = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),band)
    unit = (56 if metric=='scalars' else 32)+8*int(band>0)

    @cache
    def moves(v,row):
        a,last,_,_ = v
        result = []
        for z,u,c,w in edges.get(v,()):
            e,m,_,_ = u
            body = 8*len(w) if m==4 else 13
            pay = body+12*(a!=e)+HEADER[m][band]*((a,last)!=(e,m))
            add,next_row = copy(row,c,w,band)
            assert 0<add<=unit*z
            result.append((z,u,next_row,add,add-pay,len(w)))
        return result

    @cache
    def gap(v,row,k):
        """Largest further C minus Y with at most k units left."""
        if v==END:
            return 0
        return max((delta+gap(u,r,k-z) for z,u,r,_,delta,_ in moves(v,row)
                    if z+tail[u]<=k),default=-INF)

    @cache
    def upper(v,row,k,needed,j,raw):
        """Largest further C plus outside words. Optionally also limit bytes."""
        if (raw is not None and raw<0) or gap(v,row,k)<needed:
            return -INF
        if v==END:
            if j==0:
                return 0
            price = unit*(k+j)
            if raw is not None:
                price = min(price,(32+8*int(band>0))*(raw+j))
            return price
        return max((add+upper(u,r,k-z,needed-delta,j,None if raw is None else raw-n)
                    for z,u,r,add,delta,n in moves(v,row) if z+tail[u]<=k),default=-INF)

    @cache
    def lower(v,row,k,needed):
        """Least further Y with a specified minimum gap."""
        if gap(v,row,k)<needed:
            return INF
        if v==END:
            return 0
        return min((add-delta+lower(u,r,k-z,needed-delta)
                    for z,u,r,add,delta,_ in moves(v,row) if z+tail[u]<=k),default=INF)

    onset = 42 if metric=='scalars' else 80
    def total(n):
        return max(x-y+gap(START,h,n-first-j)+12*j for j in range(3))
    before,at = total(onset-1),total(onset)
    expect = (-18,-22,-36) if metric=='scalars' else (-6,-10,-24)
    assert before==expect[band] and at==(20,20,8)[band]
    print(metric,'band',band,'gap bounds before and at onset',before,at)
    low = min(y+lower(START,h,cap-first-j,y-x+1-12*j)+18*j for j in range(3))
    print('lower bound for a strict winner',low)
    assert low==(1329,1457,1513)[band]
    costs = []
    for length,byte_limit,_,_,_ in EXCLUSIONS[metric]:
        assert length<=cap
        if byte_limit is not None:
            assert metric=='scalars'
        if band==2:
            costs.append(length*unit)
            continue
        charges = []
        for j in range(3):
            # Reserve at least one unit for each nonempty side.
            raw = None if byte_limit is None else byte_limit-2-j
            charges.append(x+upper(START,h,length-first-j,y-x+1-12*j,j,raw))
        costs.append(max(charges))
    return low,costs


def single():
    for c,m,x in catalogue():
        for e in SET:
            if whole(e,x)==c:
                assert (e,m) in offers(c,True)[x] and e not in (15,26)
    for metric,cap,_,_,floor in LIMITS:
        network = graph(0,cap,metric)
        assert all(c!='\ufeff' for row in network[1].values() for _,_,c,_ in row)
        assert network[0]+network[2][START]==floor and floor*2>cap
        prices,costs = zip(*(bounds(metric,cap,b,network) for b in range(3)))
        for claim,upper in zip(EXCLUSIONS[metric],zip(*costs),strict=True):
            length,byte_limit,levels,narrow,middle = claim
            assert upper[:2]==(narrow,middle)
            for v in range(1,41):
                b = band_of(v)
                for level in levels:
                    k = capacity(v,level)
                    assert k<prices[b] or k>=upper[b]
            print(metric,'through',length,'byte limit',byte_limit,'aligned upper bounds',
                  upper,'excluded',levels,flush=True)


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    previous = earliest.OUT
    try:
        earliest.OUT = OUT
        for n,size,case in ((42,80,earliest.CASES[0]),*WINS):
            assert len(case[0])==n and len(bytes.fromhex(case[1]))==size
            earliest.check(*case)
    finally:
        earliest.OUT = previous


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    multiple()
    single()
    witnesses()
