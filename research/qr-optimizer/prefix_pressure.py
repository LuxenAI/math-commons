"""Exclude multiple completed leads at small Y - 5/2 times width increase."""
from itertools import product
from pathlib import Path
from subprocess import check_output, run

import multi_lead
from optimize import HEADER


ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'prefix-pressure'
TABLE = ROOT/'pressure_potential.txt'
F, R = 416, 647
HEADERS = {2:8,4:0,8:7,13:11}


def dominance():
    for mode in (1,2,4,8,13):
        narrow, middle, _ = HEADER[mode]
        assert (middle-narrow)%2==0
        adjusted = narrow - 5*((middle-narrow)//2)
        assert adjusted==(-8 if mode==4 else 9 if mode==1 else HEADERS[mode])
    labels = list(product(multi_lead.SET,HEADERS))

    def change(u,v):
        return 12*(u[0]!=v[0])+HEADERS[v[1]]*(u!=v)

    for u,v in product(labels,repeat=2):
        credit = change(u,v)
        # Rotations cost zero to open, then carry the assignment.
        assert 12*(u[0]!=v[0])<=credit
        for w in labels:
            assert change(u,w)<=credit+change(v,w)
    print('Dominance checks',len(labels)**3,flush=True)


def audit():
    phi = [0]*(65536+1131)
    lines = TABLE.read_text().splitlines()
    assert len(lines)==6100
    for line in lines:
        index,value = map(int,line.split())
        assert 0<index<len(phi) and index!=65536
        assert not phi[index] and 0<abs(value)<=64
        phi[index] = value
    lo,hi = 255,0
    data = (TMP/'lead-actions.bin').read_bytes()
    for p,r,c,s,t,e,m,cost,pad in multi_lead.RECORD.iter_unpack(data):
        if m==4:
            assert e==20 and cost in (8,16)
            cost -= 8
        d = cost+phi[s]+phi[t]-phi[c]+phi[65536+r]-phi[65536+p]
        lo,hi = min(lo,d),max(hi,d)
    assert 0<=lo<=hi<=255
    print('Adjusted body charges',lo,'through',hi,flush=True)
    first = 12+HEADERS[13]+13
    last = 12+HEADERS[8]+HEADERS[13]+3*13
    seeds = first+phi[ord('±')], last-phi[ord('豈')], last+HEADERS[13]-phi[ord('姣')]
    assert seeds==(50,78,87) and seeds[0]<=F and max(seeds[1:])<=R
    print('Opening and ending charges',*seeds,flush=True)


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
    dominance()
    audit()
    binary = TMP/'walk'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    result = check_output([binary,str(F),str(R),'pressure',TABLE,TMP],text=True)
    print(result,end='',flush=True)
    assert result.splitlines()==[
        'Reverse budget 647 keys 1163358 labels 1341530 visits 1275691',
        'Upper charge for an isolated word 117',
        'Forward budget 416 keys 1040318 labels 1461150 visits 1422416',
        'Common keys, single 6 multiple 0',
        'Multiple-lead contacts across an extra edge 0',
    ]
    floor = F+R+2-(12+max(HEADERS.values()))
    assert floor==1042
    print('Multi-lead Y - 5/2 times width increase at least',floor,flush=True)


if __name__=='__main__':
    verify()
