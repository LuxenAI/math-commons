"""Minimum input lengths for a pulse in any cyclic phase. See PULSE_REACH.md."""
from collections import defaultdict
from functools import cache
from pathlib import Path
from subprocess import run

from cuts import proofs
from earliest_dp import copy
from five_versions import sample
from mappings import PLAIN
import multi_lead
from optimize import band_of, capacity, certify, solve
from paired import declared, first, js_options
from projection import js, units
from pulse import BODY
from pulse_finish import charge
from pulse_head import SHORT as ENTRY
from pulse_records import SHORT as EXIT
from queue_cost import read
from short_lead import END, index, neighbors, words
from transfer_floor import window

TMP = Path('.tmp')
OUT = Path('out/pulse-reach')
TARGET = '·←'
ROTATED = BODY[0][6:]+BODY[0][:6],BODY[1][12:]+BODY[1][:12]
TAIL = ('·←”¤∩”↑℃§∥⊥∫♂￥臧■膏媛←詮娟∩酆樽℃舫愚⊥陟大￥蠑偏蠑ぇ蠑之蠑裂蠑蹊蠑琰蠑梧弌星邯漯崖豈比亥',
        bytes.fromhex('a1a4a1fba1a1e8a1c9a1b1a1fca1e6a1eca1cea1cd81e7a1e1818feab0a1f6b8e0e6c2a1'
                      'fb9146beeaa1c9dbbae9d7a1e6f4b3d3dea1cde8a091e5818ff4c6c6abf4c6a4a7f4c6'
                      'd6aef4c6c1d1f4c6e6fcf4c6e7fce5bc8ce6989f90afbaaae4f0d1c2e6af94e4baa5'))


def head(indices=(),size=26):
    t = ENTRY[:size]
    start = bytes.fromhex('a1b1817debf0e7fae0e6d8dfc3bfb7aa')
    return t,start+b''.join(b'\xb7' if c=='·' and i not in indices else PLAIN[c]
                            for i,c in enumerate(t[8:],8))


def verify_path(pieces,plan):
    (t,_),(cycle,cells),_ = pieces
    text,raw = sample(pieces,1)
    assert b''.join(w for e,m,w in plan.segments)==raw
    i,q,p,prev = 0,'',b'',None
    for e,m,w in plan.segments:
        assert not p or e==prev
        while w:
            c = text[i]
            byte,native = js_options(c)
            x = byte[e] if m==4 else dict(native)[m]
            assert w.startswith(x)
            j = i-len(t)
            if 0<=j<12:
                assert (e,m,x)==(28 if c=='℃' else 30,13,cells[2*j:2*j+2])
            out,p = read(e,p,x)
            assert (q+out).startswith(c)
            q = (q+out)[1:]
            i+=1
            if i in (len(t),len(t)+12):
                assert not p and q==cycle[:2]
            assert p or q or i==len(text)
            w = w[len(x):]
            prev = e
    assert i==len(text) and not p and not q


def cases():
    standard = EXIT[0],EXIT[1][:5]+EXIT[1][6:]
    tail = TAIL[0],TAIL[1][:81]+b'\xe5\xbc'+TAIL[1][83:]
    longer = tail[0],tail[1][:5]+b'\xb1'+tail[1][5:]
    return (
        ((head(),ROTATED,TAIL),91,172,3007,2981,[('L',13,13)]),
        ((head((10,)),ROTATED,tail),91,173,2975,2915,[('L',13,12),('M',15,14),('Q',18,17)]),
        ((head((10,12,14,16,22)),ROTATED,longer),91,178,2930,2720,[('H',20,19)]),
        ((head((10,12,14,16,20,22,24)),ROTATED,longer),91,180,2936,2666,[('M',15,13)]),
        ((head(size=32),BODY,standard),97,181,3360,3204,[('M',16,15),('H',22,21)]))


def examples():
    OUT.mkdir(exist_ok=True,parents=True)
    for pieces,n,b,x,y,levels in cases():
        text,raw = sample(pieces,1)
        assert (len(text),len(raw))==(n,b)
        assert js(text,raw)['implicit'] is None and (1,3) not in units(raw[:4])[text[0]]
        aligned = tuple(r['bits'] for r in proofs(text,raw))
        joint = window((text,raw))[0][0,0]
        assert aligned==tuple(solve(text,raw,i).bits for i in range(3))
        assert joint==tuple(declared(text,raw,i).bits for i in range(3))
        verify_path(pieces,declared(text,raw,1))
        print(n,'scalars',b,'bytes',aligned,joint,flush=True)
        for level,a,f in levels:
            for name,build,v,prices,amount in (
                    ('previous',certify,a,aligned,x),('paired',first,f,joint,y)):
                got,plan,png = build(text,raw,level)
                assert all(prices[band_of(k)]>capacity(k,level) for k in range(1,v))
                assert (got,plan.bits)==(v,amount) and amount==prices[band_of(v)]
                dest = OUT/f'{b}-{level}-{name}'
                dest.with_suffix('.png').write_bytes(png)
                dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                    f'{e} {m} {z.hex()}\n' for e,m,z in plan.segments))
                print(name,v,level,amount,'both readers',flush=True)


def recover(path):
    """Recover all moves between the retained exact queue keys."""
    allowed = set()
    for line in path.read_text().splitlines():
        p,*s = map(int,line.split())
        allowed.add((p,''.join(map(chr,s))))
    data = (TMP/'lead-actions.bin').read_bytes()
    positions = index(data,False)
    rows = defaultdict(set)
    for v in allowed:
        for u,w in neighbors(v,False,data,positions):
            if u in allowed:
                rows[v].add((u,w))
    labels = words(rows)
    size = len(allowed),max(len(q) for p,q in allowed),sum(map(len,rows.values()))
    assert size==(135,3,288) and sum(map(len,labels.values()))==555
    assert labels[0,TARGET]=={((0,'←”¤'),'·',15,13,b'\xa1\xa4')}
    assert all(m in (4,8,13) for row in labels.values() for _,_,_,m,_ in row)
    print('Retained peak',size[1],'moves',size[2],'labels',sum(map(len,labels.values())))
    return labels


def prices(path):
    """Maximum copy, minimum paired and maximum saving at 172 bytes."""
    rows = recover(path)
    a,b = head()
    t,r = a+ROTATED[0],b+ROTATED[1]
    assert (len(t),len(r))==(38,67)
    assert window((t+TARGET,r))[0][0,-2]==(1189,1301,1341)
    x = 0
    initial = ((0,0,0),)
    for c in t:
        n = 1 if c=='·' and r.startswith(b'\xb7') else 2
        w,r = r[:n],r[n:]
        h,initial = copy(initial,c,w,1)
        x+=h
    assert not r and x==1509 and initial==((29,4,5),(29,13,0))

    @cache
    def search(v,s,e,m,remaining):
        if v==END:
            return (0,0,0) if not remaining else None
        if remaining<=0:
            return None
        candidates = []
        for u,c,f,g,w in rows[v]:
            dx,z = copy(s,c,w,1)
            dy = charge(e,m,f,g,w,1)
            suffix = search(u,z,f,g,remaining-len(w))
            if suffix is not None:
                candidates.append((dx+suffix[0],dy+suffix[1],dx-dy+suffix[2]))
        if candidates:
            return tuple(fn(column) for fn,column in zip((max,min,max),zip(*candidates)))

    tail = search((0,TARGET),initial,30,13,105)
    assert tail==(1498,1671,-182)
    assert 2*1189+13*105>2*capacity(9,'L')
    print('Exit X at most, Y at least, X-Y at most',tail)
    bounds = x+tail[0],1301+tail[1],x-1301+tail[2]
    assert bounds==(3007,2972,26)
    print('Whole symbol X at most, Y at least, X-Y at most',bounds,flush=True)
    for level,v in zip('LMQH',(13,15,18,20),strict=True):
        assert capacity(v-1,level)<bounds[1]<=bounds[0]<=capacity(v,level)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    binary = TMP/'pulse-reach'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'pulse_reach.cpp','-o',binary],check=True)
    path = TMP/'pulse-reach.keys'
    for scale,limit,f,potential in ((24,36,336,'entry'),(16,58,400,'entry'),
                                    (24,52,422,'depth_potential.txt'),
                                    (16,105,570,'raw_potential.txt')):
        print('Scale',scale,'limit',limit,'test',potential,flush=True)
        run([binary,str(scale),str(limit),str(f),potential,TMP/'lead-actions.bin',
             TMP/'lead-copy.bin',*([path] if limit==105 else [])],check=True)
    prices(path)
    examples()


if __name__=='__main__':
    verify()
