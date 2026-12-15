"""Exclude a second completed lead through the saving thresholds."""
from collections import Counter
from itertools import product
from pathlib import Path
from struct import Struct
from subprocess import run
from tempfile import TemporaryDirectory

from mappings import units
from optimize import AN, HEADER
from projection import SET
from queue_audit import verify as enumerate_steps
from queue_cost import basic, inactive


TMP = Path('.tmp')
RECORD = Struct('<HHHHHBBBB')
LIMITS = ((565,803,1329),(625,878,1457),(648,911,1513))


def catalogue():
    # A concurrent consumer must see complete tables, even while the
    # deterministic audit regenerates them for another verifier.
    with TemporaryDirectory(dir=TMP) as folder:
        stage = Path(folder)
        generate(stage)
        for name in ('lead-actions.bin','lead-copy.bin'):
            (stage/name).replace(TMP/name)


def generate(stage):
    prefix = {}
    def key(e,p):
        return prefix.setdefault((e,p),len(prefix)+1) if p else 0

    with (stage/'lead-actions.bin').open('wb') as stream:
        def write(e,r,p,c,t,m,n):
            assert len(t)<=2 and 0 not in map(ord,c+t)
            a,b = map(ord,t.ljust(2,chr(0)))
            stream.write(RECORD.pack(key(e,r),key(e,p),ord(c) if c else 0,a,b,e,m,n,0))

        enumerate_steps(write)
        assert stream.tell()==1203932*RECORD.size

    # A cheap rotation can always pay at least this much per character.
    charge = bytearray(65536)
    for i in range(65536):
        if 0xd800<=i<0xe000:
            continue
        c = chr(i)
        possible = [8*len(x) for x in units(c).values()]
        if c in AN:
            possible.append(3 if c in AN[:10] else 5)
        charge[i] = min(16,min(possible))
    (stage/'lead-copy.bin').write_bytes(charge)


def audit():
    pages = {}
    counts = Counter()
    for p,r,c,s,t,e,m,n,pad in RECORD.iter_unpack((TMP/'lead-actions.bin').read_bytes()):
        assert e in SET and not pad and (s or not t)
        assert n in {2:(3,5),4:(8,16),8:(13,),13:(13,)}[m]
        for k in (p,r):
            if k:
                assert e in (20,25,26) and pages.setdefault(k,e)==e
        if not c:
            assert p and e in (25,26) and not t
            counts['zero']+=1
        elif not p and not r and c==s and not t:
            assert m in (8,13)
            counts['copies']+=1
        else:
            assert s or r
            if m==4:
                assert e==20 and p
            if m==2:
                assert e==25
            delta = sum(inactive(chr(d)) for d in (s,t) if d)-inactive(chr(c))
            assert delta==int(bool(r) and e==20)-int(bool(p) and e==20)
            counts['changes']+=1
    assert len(pages)==1130 and counts==dict(zero=118,copies=14090,changes=1189724)
    print('Prefixes',len(pages),counts,flush=True)


def dominance(j,fee=12):
    headers = {m:1 if j is None else h[j] for m,h in HEADER.items()}
    labels = list(product(SET,(2,4,8,13)))
    def assign(u,v):
        return fee*int(u[0]!=v[0])
    def actual(u,v):
        return assign(u,v)+headers[v[1]]*int(u!=v and not u[1]==v[1]==4)
    def copy(u):
        return 0 if u[1]==4 else min(headers[2],headers[4])
    for u,v in product(labels,repeat=2):
        credit = assign(u,v)+headers[v[1]]*int(u!=v)
        assert copy(u)+assign(u,v)<=credit+copy(v)
        for w in labels:
            assert actual(u,w)<=credit+actual(v,w)
    print('Width' if j is not None else 'Declaration weight',j if j is not None else fee,'dominance checks',len(labels)**3,flush=True)


def verify():
    TMP.mkdir(exist_ok=True)
    basic()
    catalogue()
    audit()
    binary = TMP/'multi-lead'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    for j,(f,b,price) in enumerate(LIMITS):
        dominance(j)
        peak = 12+max(HEADER[m][j]+body for m,body in ((2,5),(4,16),(8,13),(13,13)))
        assert f+b+2-peak==price
        run([binary,str(f),str(b),str(j)],check=True)
        print('Isolated peak',peak,'multi-lead price at least',price,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
