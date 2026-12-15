"""Tight prices with one more scalar than the shortest pulse. See PULSE_EXTRA.md."""
from pathlib import Path
from subprocess import run

from five_versions import sample
from joint_floor import whole
from mappings import HANZI, PLAIN, SHARED
import multi_lead
from optimize import capacity
from paired import declared
from projection import SET
from pulse_compact import JOIN, START, entries, exits, frontiers, witness
from pulse_reach import END, ROTATED, TARGET, TMP, verify_path

OUT = Path('out/pulse-extra')


def limits(head,tail):
    prices = [[],[]]
    for (i,_),left in head.items():
        for (j,_),right in tail.items():
            if i+j<=1:
                prices[i+j].extend((a[0]+b[0],y+z) for y,a in left.items() for z,b in right.items())
    base,extra = prices
    assert (len(base),len(extra))==(1113,3934)
    bounds = max(x for x,y in extra),min(y for x,y in extra),max(x-y for x,y in extra)
    assert bounds==(3229,2634,422)
    print('One interior scalar, maximum X, minimum Y, maximum X-Y',bounds)
    skip = set(PLAIN)-set(HANZI)-set(SHARED)
    assert len(skip)==12 and all(whole(e,PLAIN[c])!=c for c in skip for e in SET)
    assert max(x for x,y in base)+64<=bounds[0]
    assert min(y for x,y in base)+13>=bounds[1]
    assert max(x-y for x,y in base)+36<=bounds[2]
    assert bounds[1]-8*92>capacity(9,'L')
    for level,v,w in zip('LMQH',(13,15,19,21),(12,13,17,19),strict=True):
        assert capacity(v,level)>=bounds[0] and capacity(w-1,level)<bounds[1]
        print(level,'maximum grid drop',v,w)
    # M and H would need Y <= 2672 and X >= 3081.
    m = capacity(13,'M')
    assert max(x for x,y in extra if y<=m)==3060
    assert max(x-y for x,y in base if y<=m-13)==354
    assert max(3060,m+354+36)<=capacity(20,'H')
    # The Q maximum cannot coexist with either the M or H maximum.
    assert capacity(18,'Q')-capacity(19,'H')>=bounds[2] and m<capacity(19,'H')
    print('At Y <=',m,'X <=',max(3060,m+354+36),'including exterior words')


def examples(head,tail):
    for tag,h,t,levels in (
            ('medium',(1,54,1020),(0,106,1646),[('L',13,12),('M',15,13)]),
            ('quartile',(0,52,1021),(1,115,1786),[('Q',19,17)]),
            ('saving',(0,52,1021),(1,108,1682),[('H',21,19)]),
            ('minimum',(1,54,1020),(0,106,1614),[('M',15,13)]),
            ('maximum',(0,52,1301),(1,116,1830),[('Q',19,18)])):
        a = head[h[:2]][h[2]]
        b = tail[t[:2]][t[2]]
        pieces = a[1:],ROTATED,b[1:]
        text,raw = sample(pieces,1)
        assert len(text)==92 and len(raw)==h[1]+24+t[1]
        verify_path(pieces,declared(text,raw,1))
        witness(tag,text,raw,a[0]+b[0],h[2]+t[2],levels,OUT)


def proof(path):
    edges,goal = entries()
    head = frontiers(edges,(),goal,26,START,1)
    tail = frontiers(exits(path,1),(0,TARGET),END,53,JOIN,1)
    assert (sum(map(len,head.values())),sum(map(len,tail.values())))==(152,56)
    limits(head,tail)
    examples(head,tail)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    binary = TMP/'pulse-extra'
    path = TMP/'pulse-extra.keys'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'pulse_reach.cpp','-o',binary],check=True)
    run([binary,'24','54','446','depth_potential.txt',TMP/'lead-actions.bin',
         TMP/'lead-copy.bin',path,'1'],check=True)
    proof(path)


if __name__=='__main__':
    verify()
