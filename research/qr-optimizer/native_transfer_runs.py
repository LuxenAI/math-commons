"""Prove a positive overhead for any shift, independent of completed lead."""
from io import StringIO
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_carry import ROOT, trim
from native_limit import pages, table
from native_transfer import verify


def edge(prev, cell):
    """Extend either boundary. Label 31 means its Hanzi run is still undecided."""
    if prev is None:
        return cell, 0
    e,m = prev
    f,k = cell
    same = (m==20)==(k==20)
    merge = same and (m==k or m==31 or k==31)
    extra = (f!=e)*(12+(14 if k==20 else 18)*same)
    if same and k==31:
        k = m
    return (f,k), 117*merge+extra


def prepare():
    """Keep the carry search flags, setting every potential and delta to zero."""
    local = list(table())
    special = {(p,r,e,m,w):c for p,c,r,t,e,m,w in local if p and c and c==t}
    empty = [(p,r,e,m,w) for p,c,r,t,e,m,w in local if not c]
    assert len(special)==len(empty)==15 and set(empty)==special.keys()
    assert [(special[p,r,e,m,w],e,m) for p,r,e,m,w in empty if not r]==[(ord('亥'),26,13)]
    assert all(c==0 or r or t for p,c,r,t,e,m,w in local)
    dual = {c for p,c,r,t,e,m,w in local if c and len(pages(m,w))>1}
    assert len(dual)==113 and ord('”') in dual and not dual.intersection(map(ord,'亥·±'))
    labels = {(e,31 if len(q:=pages(m,w))==2 else q[0]) for p,c,r,t,e,m,w in local}
    labels |= {(f,m) for f,k in labels if k==31 for m in (29,30)}
    keys = [None]+sorted(labels)
    idx = {k:i for i,k in enumerate(keys)}
    assert len(keys)==57

    buf = StringIO()
    print(idx[15,31],0,len(dual),*sorted(dual),file=buf)
    for prev in keys:
        for _ in range(4):
            print(0,0,file=buf)
        for k in keys[1:]:
            v,cost = edge(prev,k)
            print(idx[v],cost,file=buf)
    rows = []
    for p,c,r,t,e,m,w in local:
        q = pages(m,w)
        k = e, 31 if len(q)==2 else q[0]
        u = c or special[p,r,e,m,w]
        flag = 2 if u in dual else int(u==ord('·'))
        rows.append((p,c,r,t&65535,t>>16,idx[k],flag))
    for row in trim(rows):
        print(*row,0,0,0,0,file=buf)
    return buf.getvalue()


def check(left=610,right=745):
    assert left>0 and right>0
    data = prepare()
    print('Run thresholds',left,right,flush=True)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'runs'
        run(['g++','-std=c++17','-O3','-DPRICE_SCALE=1',ROOT/'native_carry.cpp','-o',exe],check=True)
        out = check_output([exe,str(left),str(right)],input=data,text=True)
        assert 'Forward ' in out and 'Reverse ' in out
        print(out,end='')
    print('Shift overhead T >=',left+right)
    verify(left+right)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
