"""Exclude an inexpensive multiple lead without packed words in the interval."""
from itertools import product
from pathlib import Path
from subprocess import check_output, run

import multi_lead
from optimize import HEADER


ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'prefix-q-multi'
F, R = 563, 740
NATIVE = {8:3,13:11}


def charges():
    assert HEADER[4][1]==20
    assert all(2*(HEADER[m][1]+13)-51==c for m,c in NATIVE.items())
    assert 24+11==35 and 24+3+26+11==64 and 24+11+3+11==49
    labels = list(product(multi_lead.SET,(4,8,13)))

    def link(u,v):
        (a,m),(b,n) = u,v
        repeat = 26-NATIVE[n] if n==m and n!=4 else 0
        return (24 if a!=b else repeat)+20*((m==4)!=(n==4))

    for u,v in product(labels,repeat=2):
        credit = 24*(u[0]!=v[0])+43*(u[1]!=v[1])
        # A rotation carries the assignment, so up to 24 may still be due.
        assert 20*(u[1]!=4)+24*(u[0]!=v[0])<=credit+20*(v[1]!=4)
        for w in labels:
            assert link(u,w)<=credit+link(v,w)
    print('Dominance checks',len(labels)**3,flush=True)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True,parents=True)
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    data = (TMP/'lead-actions.bin').read_bytes()
    packed = 0
    for p,r,c,s,t,e,m,cost,pad in multi_lead.RECORD.iter_unpack(data):
        # A packed move from the empty queue would have to end the
        # interval immediately, which is impossible by the forced ending.
        if m==2:
            assert (c or not (r or s or t))
            packed += 1
        assert not s or s>=64 or c==s
        assert not t or t>=64
    assert packed==1905
    print('Omitted packed edges',packed,flush=True)
    charges()
    binary = TMP/'walk'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    result = check_output([binary,str(F),str(R),'0','nonpacked-q',TMP],text=True)
    print(result,end='',flush=True)
    assert result.splitlines()==[
        'Reverse budget 740 keys 3956558 labels 6281024 visits 6006895',
        'Upper charge for an isolated word 76',
        'Forward budget 563 keys 2457073 labels 4628984 visits 4474670',
        'Common keys, single 13 multiple 0',
        'Multiple-lead contacts across an extra edge 0',
    ]
    floor = F+R+2-24
    assert floor==1281
    print('Without packed words, multiple-lead 2Y - 51r at least',floor,flush=True)


if __name__=='__main__':
    verify()
