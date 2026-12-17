"""Sharp cost and length bounds for the one-byte insert in parallel_example.py."""
from collections import defaultdict
from functools import cache
import json
from pathlib import Path

from mappings import ONE, units
from optimize import capacity
from parallel_bound import price
from parallel_example import example


def pages(c):
    words = defaultdict(int)
    for e,word in units(c).items():
        if len(word)==1 and word[0]>=128:
            words[word[0]] |= 1<<e
    return words


def advance(mask,choices):
    # Each changed Byte page costs 32 bits in addition to the data.
    return (mask & choices,1) if mask & choices else (choices,5)


def extra(text,data,first,last):
    mask = 1<<first
    total = 0
    for c,x in zip(text,data,strict=True):
        mask,increase = advance(mask,pages(c)[x])
        total += increase
    return total+4*(not (mask & (1<<last)))-4*(first!=last)


def upper_old():
    # In units of eight bits, bound the greatest old minimum attainable
    # at each new price by storing the maximum at identical states.
    transitions = defaultdict(set)
    alphabet = set(ONE)|set(map(chr,range(0xff61,0xffa0)))
    for c in alphabet:
        row = pages(c)
        for x,p in row.items():
            for y,q in row.items():
                transitions[y].add((x,p,q))

    @cache
    def successors(key):
        pending,old,new = key
        out = []
        for x,p,q in transitions[pending]:
            mask,delta = advance(old,p)
            while q:
                bit = q & -q
                q ^= bit
                out.append(((x,mask,bit),delta,1 if bit==new else 5))
        return out

    # New cost before closing is at most 65 + 4 units, since the
    # final merger can save at most four.
    rows = [{} for _ in range(70)]
    rows[0][0xb7,1<<26,1<<24] = 0
    attainable = [0]*66
    for value,row in enumerate(rows):
        for key,total in row.items():
            byte,old,new = key
            final = value-4*(new==1<<20)
            if byte==0xb7 and 0<=final<=65:
                result = total+4*(not old & (1<<26))
                attainable[final] = max(attainable[final],result)
            for after,dx,dy in successors(key):
                if value+dy>=len(rows):
                    continue
                nxt = rows[value+dy]
                if total+dx>nxt.get(after,-1):
                    nxt[after] = total+dx
    print('States',sum(map(len,rows)),'reachable byte transitions',sum(map(len,transitions.values())))
    return attainable


def verify():
    t,r = example('base')
    x = price(t,r,False,2)[0]
    y = price(t,r,True,2)[0]
    assert (x,y)==(20360,14738)
    need = capacity(39,'L')+1-x
    cfg = json.loads(Path(__file__).with_name('parallel_case.json').read_text())
    a,body = cfg['connector'],bytes.fromhex(cfg['pairing'])
    assert len(a)==len(body)==53 and body[-1]==0xb7
    assert 40*(len(a)-1)+32<need
    dx = 8*extra(a,body,26,26)
    dy = 8*extra(a,b'\xb7'+body[:-1],24,20)
    assert (dx,dy)==(2152,520)
    assert x+dx==22512 and y+dy==15258
    table = upper_old()
    assert 8*max(table[:65])<need<=dx<=8*table[65]
    print('Old increase needed',need,'bits. Maximum below 520 new bits',8*max(table[:65]))
    print('Sharp minimum in this model',len(a),'scalars and',dy,'bits. Old increase',dx)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
