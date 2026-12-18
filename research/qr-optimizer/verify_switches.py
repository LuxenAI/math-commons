"""Differential replay for the two predecessor prices used by both solvers."""
from contextlib import ExitStack
from itertools import product
from pathlib import Path
from random import Random
from unittest.mock import patch

import optimize
import paired
from earliest import CASES
from mappings import units
from orbit import example


def structural():
    count = 0
    for pages in product((0,1,2),repeat=5):
        for costs in product((0,1,2),repeat=5):
            leaders = {}
            prior = {}
            for prev,cost in zip(pages,costs):
                extra = optimize.switches(leaders,0,prev,cost)
                for e in (1,2,3):
                    if e==prev:
                        continue
                    if extra is not None and e!=extra:
                        assert prior[e]<=cost
                        count += 1
                    prior[e] = min(prior.get(e,100),cost)
    print('Histories',9**5,'provably dominated changes',count,flush=True)


def inputs():
    for text,raw,*_ in CASES:
        yield text,bytes.fromhex(raw)
    for k in (0,2,17):
        yield example(k)
    for s in ('0','A','A0a','A\ufeff','\ufeff0','\ufeff０','0\ufeff0',
              '€00','¶ﾎ2ﾃ','000A0','B:2カ','ĄA000','00♣','😭00A','£A0€',
              '00·','ﾅﾅ','ｺｲﾝﾛｯｶｰ','A5００','\u20ac\u0104','0000000'):
        yield s,s.encode()
    rng = Random(8907)
    for j in range(120):
        text = ''.join(rng.choices('0A1aB1+3. i:£€Ą\ufeffﾅ京±亥”·𠀀',
                                   k=rng.randrange(1,12)))
        raw = b''.join(rng.choice(sorted(set(units(c).values()))) for c in text)
        if j%7==0:
            raw = raw[:-1]+b'?'
        yield text,raw


def run(module,fn,text,raw,band,full):
    count = 0
    pack = module.pack
    def price(*args):
        nonlocal count
        count += 1
        return pack(*args)
    with ExitStack() as stack:
        stack.enter_context(patch.object(module,'pack',price))
        if full:
            stack.enter_context(patch.object(module,'switches',lambda *args:None))
            if module is optimize:
                stack.enter_context(patch.object(module,'reduced_offers',
                                    lambda c,expanded,prev,extra:optimize.offers(c,expanded)))
        return fn(text,raw,band),count


def compare(module,fn,t,r,j):
    old,a = run(module,fn,t,r,j,True)
    new,b = run(module,fn,t,r,j,False)
    assert old==new,(t,r.hex(),j,fn,old,new)
    assert a>=b
    return a,b


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    structural()
    for module,fn in ((optimize,optimize.solve),(paired,paired.declared)):
        before = after = trials = 0
        for t,r in inputs():
            for j in range(3):
                a,b = compare(module,fn,t,r,j)
                before += a
                after += b
                trials += 1
        assert before>after
        print(fn.__name__,'equal complete plans or failures',trials,'prices',
              before,after,flush=True)
        for t in ('0'*64,('0'*9+'A'+'0'*9+'a')*5):
            a,b = compare(module,fn,t,t.encode(),1)
            print(fn.__name__,len(t),'ASCII scalars',a,b,flush=True)
        path = Path('out/gap-h-short/paired.txt')
        text,hex_data,*_ = path.read_text().splitlines()
        a,b = compare(module,fn,text,bytes.fromhex(hex_data),2 if module is optimize else 1)
        assert b<a
        print(fn.__name__,len(text),'H scalars',a,b,flush=True)


if __name__=='__main__':
    verify()
