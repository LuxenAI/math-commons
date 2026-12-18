"""Sharp asymptotic lower bounds for one-scalar-ahead cycles. See NATIVE_RATIO.md."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
from subprocess import check_output

import joint_floor as joint
from mappings import clean
from optimize import offers
from projection import HEADER, SET

A=(385,410,430)
B=(291,314,334)


def alphabet():
    """Every non-ASCII BMP symbol with a declared aligned spelling."""
    table=defaultdict(dict)
    for i in range(128,65536):
        c=chr(i)
        if not clean(c) or c in ('\ufffd','\ufeff'):
            continue
        for word,pairs in offers(c,True).items():
            labels={(e,m) for e,m in pairs if e>0}
            if labels:
                assert 1<=len(word)<=3
                if len(word)==3:
                    assert word==c.encode() and labels=={(26,4)}
                table[word][c]=labels
    return table


def graph(table):
    """Offer each word with all valid physical native modes or Byte labels."""
    queries=[]
    next_char=defaultdict(list)
    for x in sorted(table):
        if len(x)==3:
            continue
        if len(x)==2:
            for m in (8,13):
                queries.append((m,0,x))
        for e in sorted(SET):
            d=joint.whole(e,x)
            if len(d)==1 and clean(d) and d not in ('\ufffd','\ufeff') and not d.isascii():
                queries.append((4,e,x))
                next_char[x].append((e,d))
    arg=json.dumps([(m,e,x.hex()) for m,e,x in queries]).encode()
    driver=Path(joint.__file__).with_suffix('.js')
    labels,result=json.loads(check_output(['node',str(driver)],input=arg))
    assert set(labels)==SET|{0,1,170}
    decode=dict(zip(queries,result,strict=True))
    edges=defaultdict(list)
    for x,allowed in table.items():
        if len(x)==3:
            c,=allowed
            edges[c].append((c,x,26,4))
            continue
        for e,d in next_char[x]:
            for m in ((4,8,13) if len(x)==2 else (4,)):
                c=decode[m,e if m==4 else 0,x]
                if c in allowed:
                    edges[c].append((d,x,e,m))
    return edges


def components(edges):
    """Kosaraju on character vertices. A repeated walk stays in one SCC."""
    adj={c:{d for d,*_ in row if c!=d} for c,row in edges.items()}
    rev=defaultdict(list)
    for c,row in adj.items():
        for d in row:
            rev[d].append(c)
    seen=set()
    post=[]
    for c in sorted(adj):
        if c in seen:
            continue
        stack=[(c,False)]
        while stack:
            v,done=stack.pop()
            if done:
                post.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v,True))
                stack.extend((d,False) for d in adj.get(v,()))
    seen.clear()
    for c in reversed(post):
        if c in seen:
            continue
        part=set()
        todo=[c]
        while todo:
            v=todo.pop()
            if v in seen:
                continue
            seen.add(v)
            part.add(v)
            todo.extend(rev[v])
        yield part


def price(mode,n):
    return 8*n if mode==4 else 13


def recurrent(edges,table):
    direct=0
    blocks=[]
    active=Counter()
    for part in components(edges):
        rows=[]
        for c in sorted(part):
            for d,x,e,m in edges.get(c,()):
                if d not in part:
                    continue
                allowed=table[x][c]
                if len(part)==1:
                    assert (3 if e==27 else e,m) in allowed
                    direct+=1
                    continue
                if (20,8) in allowed:
                    q,k=20,8
                elif (29,13) in allowed:
                    q,k=29,13
                else:
                    q,k=e,4
                    assert m==4
                assert (q,k) in allowed and (q,4) in allowed
                rows.append((c,d,x,e,m,q,k))
        if len(part)>1:
            active[len(part)]+=1
            blocks.append(rows)
    assert active=={2:860,3:32,4:1,6:1,7:1} and direct==92582
    assert sum(map(len,blocks))==10061
    print('Direct self-loops',direct,'nontrivial SCCs',dict(sorted(active.items())))
    print('Recurrent edges in nontrivial SCCs',sum(map(len,blocks)))
    return blocks


def transitions(rows,i,j):
    # The last flag marks a newly opened narrow Hanzi run. A singleton
    # saves at least one bit by spelling the same bytes as Byte.
    states=[(*r,f) for r in rows for f in range(2 if i==0 and r[-1]==13 else 1)]
    arcs=[]
    for u,(_,c,_,e,m,q,k,flag) in enumerate(states):
        for v,(d,_,x,a,h,b,l,new) in enumerate(states):
            if c!=d:
                continue
            same=(q,k)==(b,l)
            if new!=int(i==0 and l==13 and not same):
                continue
            old=price(l,len(x))+12*(b!=q)+HEADER[l][i]*(not same)-int(flag and not same)
            fresh=price(h,len(x))+12*(a!=e)+HEADER[h][j]*((a,h)!=(e,m))
            arcs.append((u,v,old,fresh))
    return states,arcs


def potential(n,arcs,i,j):
    # Integer difference constraints. Only the final inequalities
    # are needed for the certificate.
    weights=[(u,v,A[i]*y-B[j]*x) for u,v,x,y in arcs]
    p=[0]*n
    for _ in range(n):
        changed=False
        for u,v,w in weights:
            if p[u]+w<p[v]:
                p[v]=p[u]+w
                changed=True
        if not changed:
            break
    assert all(w+p[u]-p[v]>=0 for u,v,w in weights)
    return p


def cover(blocks):
    for i in range(3):
        for j in range(3):
            assert min(A[i]*(d+HEADER[m][j])-B[j]*(d+HEADER[m][i])
                       for m,d in ((4,8),(8,13),(13,13)))>=0
            low=nodes=links=0
            for rows in blocks:
                states,arcs=transitions(rows,i,j)
                p=potential(len(states),arcs,i,j)
                low=min(low,min(p))
                nodes+=len(states)
                links+=len(arcs)
            print(i,j,Fraction(B[j],A[i]),nodes,links,low)


def witness(blocks):
    """Sharp ten-cell period and one compatible pair of fixed ends."""
    from optimize import solve, certify
    from paired import declared, first
    from transfer_floor import join, transfer

    head=('€”±÷膀基諮躐椿暑嵌И葉靴悒褶鬻',
          bytes.fromhex('80a1b1a1c08180b0f28aee8e90f5f1b4bbcaeec7b684499774d1a5e3a8e5f7e2f6'))
    body=('怫怫鬻鬻褶褶褶鬻鬻怫',bytes.fromhex('9c87e2f6e2f6e5f7e5f7f1dee5f7e5f7e2f6e2f6'))
    tail=('怫鲇柒ま引裸ﾂ翊奏犁ﾀ鄲瑛懊冕ﾃ眦莊莪簿移痄遭ﾔ籌夙轧羅鞅貪宴ﾑ醵囑骖跟躲ｶ羝嘶驼邯漯崖豈比亥',
          bytes.fromhex('9c87f6d3c6e2a4de88f8c2e3c2f1b4d7e0c0e7c0e7c0e7f8b0c3c3e1c3edf6'
                        'e4b5ddadb2bed2c6f0e4d4e2d4e2d48f67d4fe9785f7b1e6c3d1e7d1f5b69a'
                        '96e6eeb8fab6e3b6e3b69a7ccdd5baaae4f0d1c2e6af94e4baa5'))
    for t,r in (head,tail):
        assert all(e>0 for e,_,_ in solve(t,r,2).segments)

    # No old plan can enter or leave the repeated body off its nominal cut.
    # Refuse a partial final word that could reach into an unknown byte.
    live={0}
    for h in head[0]:
        nxt=set()
        for p in live:
            z=head[1][p:]
            for x in offers(h,True):
                assert not (len(x)>len(z) and x.startswith(z))
                if z.startswith(x):
                    nxt.add(p+len(x))
        live=nxt
    assert live=={len(head[1])}
    assert all(e>0 for e,m in offers('€',True)[b'\x80'])
    text,raw=body
    for z,c in enumerate(text):
        r=raw[2*z:]
        x=r[:2]
        options=offers(c,True)
        assert [w for w in options if r.startswith(w) or w.startswith(r)]==[x]
        q,k=(29,13) if z%2 else (20,8)
        assert {(e,m) for e,m in options[x] if e>0}=={(q,4),(q,k)}

    # Verify a closed walk with exactly the claimed two weights.
    rows,=[row for row in blocks if any(a=='怫' for a,*_ in row)]
    for i in range(3):
        for j in range(3):
            states,arcs=transitions(rows,i,j)
            labels=[]
            for z,c in enumerate(text):
                q,k=(29,13) if z%2 else (20,8)
                e=20 if z<5 else 29
                m=4 if j==0 and e==29 and k==13 else k
                flag=int(k==13 and i==0)
                label=(c,text[(z+1)%len(text)],raw[2*z:2*z+2],e,m,q,k,flag)
                labels.append(states.index(label))
            weights={(u,v):(x,y) for u,v,x,y in arcs}
            walk=[weights[u,v] for u,v in zip(labels,labels[1:]+labels[:1])]
            assert tuple(map(sum,zip(*walk)))==(A[i],B[j])

    # Force declarations only after the first copy. The shifted cost
    # in the independent two-reader lower bound matches this cycle.
    table=transfer(join(head,body),body,tail)
    print('Equality example',table,flush=True)
    assert table.repeat=={(0,0):{(0,0):A},(1,0):{(1,0):B}}
    assert set(table.start)==set(table.finish)=={(0,0),(1,0)}
    n=24
    t,r=join(join(head,(text*n,raw*n)),tail)
    old=tuple(solve(t,r,i).bits for i in range(3))
    fresh=tuple(declared(t,r,i).bits for i in range(3))
    assert old==(10928,11646,12180)
    assert fresh==table.price(n-1)==(9097,9801,10377)
    a,x,_=certify(t,r,'L')
    b,y,_=first(t,r,'L')
    assert (a,x.bits,b,y.bits)==(28,12180,25,9801)
    print(n,'copies',old,fresh,'L',a,x.bits,'to',b,y.bits,'both readers')


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    table=alphabet()
    edges=graph(table)
    print('Raw words',len(table),'vertices',len(edges),'edges',sum(map(len,edges.values())))
    assert (len(table),len(edges),sum(map(len,edges.values())))==(75176,56926,128905)
    blocks=recurrent(edges,table)
    cover(blocks)
    witness(blocks)


if __name__=='__main__':
    verify()
