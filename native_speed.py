"""Compare the three-band native solver with the independent single-band code."""
from argparse import ArgumentParser
from statistics import median
from time import perf_counter
from zipfile import ZipFile

from native_atlas import ARCHIVE
from native_exact import _choices,declared,readings,shortest
from native_exact_check import sample
from native_fast import samples
from native_pair import cells


def examples():
    for t,r in samples():
        yield 'guard',t,r
    with ZipFile(ARCHIVE) as z:
        for e in 'LMQH':
            for v in range(1,41):
                t,h = z.read(f'{e}-{v}.txt').decode('utf8').splitlines()
                yield 'prices',t,bytes.fromhex(h)
    t,r,_ = sample('mark')
    yield 'forced',t,r
    for n in (2,4,8):
        yield 'forced',t*n,r*n


def reference(text,data):
    plans = tuple(shortest(text,data,b) for b in range(3))
    assert all(plans) or not any(plans)
    return plans if plans[0] else None


def check():
    groups = {}
    for label,text,raw in examples():
        tape = list(cells(text,raw))
        groups.setdefault(label,[]).append((text,tape))
    assert [len(g) for g in groups.values()]==[174,160,4]
    for label,examples_ in groups.items():
        _choices.cache_clear()
        before = readings.cache_info()
        old = [reference(t,d) for t,d in examples_]
        after = readings.cache_info()
        visits = (after.hits-before.hits)+(after.misses-before.misses)
        scans = [declared(t,d) for t,d in examples_]
        calls = _choices.cache_info()
        assert visits==3*(calls.hits+calls.misses)
        assert old==scans
        print(label,'inputs',len(scans),'cells',sum(len(t) for t,d in examples_),
              'identical plans',len(scans)*3,'state visits',visits,'to',visits//3)
    return groups


def benchmark(groups,repeat):
    assert repeat>0
    for label,items in groups.items():
        for t,d in items:
            assert reference(t,d)==declared(t,d)
        times = {f:[] for f in (reference,declared)}
        for i in range(repeat):
            for f in ((declared,reference) if i%2 else (reference,declared)):
                t0 = perf_counter()
                for t,d in items:
                    f(t,d)
                times[f].append(perf_counter()-t0)
        old,new = median(times[reference]),median(times[declared])
        print(label,'median seconds',format(old,'.5f'),format(new,'.5f'),
              'ratio',format(old/new,'.2f'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--benchmark',type=int,default=0)
    args = parser.parse_args()
    corpus = check()
    if args.benchmark:
        benchmark(corpus,args.benchmark)
