"""Enumerate all orders, modes and packing phases for small six-class counts."""
from collections import Counter
from functools import cache
from math import comb

import emit
from guess import agrees
from mappings import units
from optimize import capacity
from text_bounds import bounds
from text_classes import minimum, witness
from text_qr import plans
from utf8_independent import HEAD, STEP
from verify_text_bounds import setup


def edges(page_table,band):
    @cache
    def advance(page,mode,phase,count,short):
        out = {}
        for p,row in page_table.items():
            if p!=page and (page<0 or p<=0):
                continue
            for m,u,length in row:
                opening = (p,m)!=(page,mode)
                pos = 0 if opening else phase
                cost = 12*(page!=p)+HEAD[m][band]*opening+STEP[m][pos]*length
                target = (p,m,(pos+1)%len(STEP[m]),
                          min(10,count+int(m==4 and u==1)) if p==-20 else 0,
                          short or (p==-20 and m==4 and u==3 and length==1))
                indices = (u+1,) if u>1 else {1:(0,),2:(0,1),4:(0,1,2)}[m]
                for i in indices:
                    k = target,i
                    if k not in out or cost<out[k]:
                        out[k] = cost
        return tuple((w,i,d) for (w,i),d in out.items())
    return advance


def check_guess():
    words = [units(chr(i))[20] for i in range(0xff61,0xffa0)]
    assert words==[bytes([b]) for b in range(0xa1,0xe0)]
    for x in words:
        for i in range(11):
            assert not agrees(b'0'*i+x+b'a'*(10-i),-20)
    assert agrees(b'\xb6'+b'a'*9,-20)
    assert agrees('漢'.encode('shift_jis')+b'a'*1000,-20)
    print('Checked 63 halfwidth bytes at all 11 offsets')


def verify(limit=12,readers=False):
    check_guess()
    for declared in (False,True):
        allowed = dict(setup(declared))
        for band,v in enumerate((9,15,27)):
            advance = edges(allowed,band)
            current = {(0,)*6:{(p,0,0,0,False):0 for p in allowed if p<=0}}
            seen = Counter()
            checks = {}
            for n in range(1,limit+1):
                nxt = {}
                for counts,row in current.items():
                    targets = [nxt.setdefault(counts[:i]+(counts[i]+1,)+counts[i+1:],{}) for i in range(6)]
                    for state,x in row.items():
                        for target,i,delta in advance(*state):
                            dest = targets[i]
                            if x+delta<dest.get(target,10**9):
                                dest[target] = x+delta
                current = nxt
                for counts,row in current.items():
                    best = min(d for (p,m,r,num,short),d in row.items()
                               if p and not (short and num==10 and counts[3:]==(0,1,0)))
                    cost,kind,text,plan = witness(counts,band,declared)
                    assert best==cost,(counts,band,declared,best,cost,kind)
                    assert len(emit.stream(v,plan))==best
                    four = (sum(counts[:3]),)+counts[3:]
                    old = bounds(four,band,declared)[0]
                    assert old<=cost
                    seen['improved' if old<cost else 'equal'] += 1
                    if readers and cost<=capacity(v,'L'):
                        key = kind,tuple((e,m) for e,m,w in plan)
                        checks[key] = text,plan,cost
            assert sum(seen.values())==comb(limit+6,6)-1
            for text,plan,cost in checks.values():
                assert next(plans(text,band,declared=declared)).bits==cost
                emit.render(text,b''.join(w for e,m,w in plan),'L',v,plan)
            print('Declared',declared,'band',band,'cases',sum(seen.values()),
                  'stronger',seen['improved'],'both readers',len(checks),flush=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument('--readers',action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(readers=args.readers)
