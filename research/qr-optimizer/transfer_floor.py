"""Forced declarations and independent reader offsets for repeated QR inputs.

See TRANSFER_FLOOR.md. All raw positions are byte offsets. A text position
on either side counts Unicode scalars, independently of the other side.
"""
from dataclasses import dataclass
from functools import cache
import json
from pathlib import Path
from subprocess import check_output

import joint_floor as joint
from joint_floor import FEE, ZERO, add, root, whole
from projection import AN, HEADER, SET, units


def relax(row,key,values):
    row[key]=tuple(map(min,row[key],values)) if key in row else values


def join(left,right):
    return left[0]+right[0],left[1]+right[1]


def cut(piece,body,offset):
    """Prove that a C++ declaration is necessary just before the body."""
    t,r=join(piece,body)
    m=len(piece[1])
    assert len(r)>=m+4 and m>0
    live=[set() for _ in range(m+1)]
    live[0].add((offset,0))
    for i,row in enumerate(live[:-1]):
        for x,_ in row:
            assert x<len(t)
            for n,e in units(r[i:i+4]).get(t[x],()):
                assert i+n<=m, 'A C++ word could cross this cut'
                live[i+n].add((x+1,e))
    for x,e in live[m]:
        assert x<len(t)
        assert all(q!=e for n,q in units(r[m:m+4]).get(t[x],())), 'Possible same declaration'


def matches(t,start,out,open_end):
    if open_end and len(out)>len(t)-start:
        assert not out.startswith(t[start:]), 'Insufficient known text after cut'
    return t.startswith(out,start)


def cpp(t,r,offset,open_end):
    """Try every block end under every possible initial C++ assignment."""
    rows=[{} for _ in range(len(r)+1)]
    rows[0][offset]=[]
    for i,row in enumerate(rows[:-1]):
        for x,edges in row.items():
            if open_end:
                assert x<len(t)
            if x==len(t):
                continue
            for n,e in units(r[i:i+4]).get(t[x],()):
                for j in range(i+n,len(r)+1):
                    out=whole(e,r[i:j])
                    if matches(t,x,out,open_end):
                        p=x+len(out)
                        edges.append((j,e,p))
                        rows[j].setdefault(p,[])
    return rows


def js(r,rows):
    """All QR modes within each possible complete C++ block."""
    queries=set()
    largest=0
    # For a fixed start u and assignment, candidate segment ends from
    # overlapping declared blocks form a nested set of prefixes.
    limit={}
    for i,row in enumerate(rows):
        for edges in row.values():
            for j,e,_ in edges:
                largest=max(largest,j-i)
                assert j-i<=255, 'Check segment counts on longer blocks'
                for u in range(i,j):
                    limit[u,e]=max(limit.get((u,e),0),j)
    for (u,e),j in limit.items():
        for v in range(u+1,j+1):
            queries.add((4,e,r[u:v]))
            if (v-u)%2==0:
                for m in (8,13):
                    queries.add((m,0,r[u:v]))
    req=sorted(queries)
    arg=json.dumps([(m,e,data.hex()) for m,e,data in req]).encode()
    driver=Path(joint.__file__).with_suffix('.js')
    labels,answer=json.loads(check_output(['node',str(driver)],input=arg))
    assert set(labels)==SET|{0,1,170}
    decode=dict(zip(req,answer,strict=True))

    @cache
    def segments(e,data):
        n=len(data)
        out=[]
        if all(x in AN for x in data):
            out.append((data.decode('ascii'),2,(11*n+1)//2))
            if data.isdigit():
                out.append((data.decode('ascii'),1,(10*n+2)//3))
        for m in ((4,8,13) if n%2==0 else (4,)):
            text=decode[m,e if m==4 else 0,data]
            if text is not None:
                out.append((text,m,8*n if m==4 else 13*(n//2)))
        return [(z,add(HEADER[m],(v,)*3)) for z,m,v in out]
    return segments,largest


def window(piece,state=(0,0),body=None):
    """When followed by a body, return all viable offsets into its text."""
    own,r=piece
    t=own
    open_end=body is not None
    x0,y0=state
    if open_end:
        cut(piece,body,x0)
        t+=body[0]
    assert 0<=x0<=len(t) and 0<=y0<=len(t)
    rows=cpp(t,r,x0,open_end)
    segments,largest=js(r,rows)

    @cache
    def inside(i,j,e,y):
        dp=[{} for _ in range(j-i+1)]
        dp[0][y]=FEE
        for u in range(i,j):
            if not dp[u-i]:
                continue
            for v in range(u+1,j+1):
                for out,bits in segments(e,r[u:v]):
                    for pos,price in dp[u-i].items():
                        if matches(t,pos,out,open_end):
                            relax(dp[v-i],pos+len(out),add(price,bits))
        return dp

    dp=[{} for _ in rows]
    dp[0][state]=ZERO
    for i,row in enumerate(dp):
        for (x,y),cost in row.items():
            # Reuse prefix prices. A segmentation ending at j only
            # visits offsets <= j, even if the DP continues beyond j.
            ends={}
            for j,e,p in rows[i][x]:
                ends[e]=max(ends.get(e,0),j)
            for j,e,p in rows[i][x]:
                for q,bits in inside(i,ends[e],e,y)[j-i].items():
                    relax(dp[j],(p,q),add(cost,bits))
    result={(x-len(own),y-len(own)):v for (x,y),v in dp[-1].items()}
    if open_end:
        assert all(0<=min(a,b) and max(a,b)<len(body[0]) for a,b in result), 'Need more context'
    return result,largest


@dataclass
class Transfer:
    zero: tuple
    start: dict
    repeat: dict
    finish: dict
    max_block: int

    def price(self,n):
        if not isinstance(n,int) or n<0:
            raise ValueError('Expected a nonnegative integer')
        if n==0:
            return self.zero
        if all(set(edges)=={k} for k,edges in self.repeat.items()):
            choices=[add(add(v,self.finish[s]),tuple((n-1)*p for p in self.repeat[s][s]))
                     for s,v in self.start.items() if s in self.finish]
            if not choices:
                raise ValueError('No accepting endpoint')
            return tuple(map(min,zip(*choices)))
        row=self.start
        for _ in range(n-1):
            nxt={}
            for s,v in row.items():
                for d,extra in self.repeat[s].items():
                    relax(nxt,d,add(v,extra))
            row=nxt
        found=[add(v,self.finish[s]) for s,v in row.items() if s in self.finish]
        if not found:
            raise ValueError('No accepting endpoint')
        return tuple(map(min,zip(*found)))


def transfer(head,body,tail):
    """Return the three-band cost table for head + body repeated n times + tail."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    text,_=join(head,join(body,tail))
    assert '\ufffd' not in text and len(head[1])>=4
    root(*head)
    first,h=window(head,body=body)
    base,z=window(join(head,tail))
    repeat,finish={},{}
    work=set(first)
    maximum=max(z,h)
    while work:
        s=work.pop()
        repeat[s],a=window(body,s,body)
        end,b=window(join(body,tail),s)
        maximum=max(maximum,a,b)
        if (0,0) in end:
            finish[s]=end[0,0]
        work.update(repeat[s].keys()-repeat.keys())
    return Transfer(base[0,0],first,repeat,finish,maximum)


def test_inputs():
    """Two heads using the six-scalar body and one overlapping tail."""
    t,r=joint.example(1)
    body=t[8:14],r[14:26]
    tail=('癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡翡醵醵囑骖跟跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯崖豈比亥',
          bytes.fromhex('b9efe1a1e1a190b9d7de979ceefee8dfcddea95bc0a4c0a4dbd69486c5e3'
                        'c5bb42f4e4f4e4f5b69a96e6eee6eeb8f2b8fab8fab6e3b6f4c6e3b6e3b6'
                        '9a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5'))
    a=('€”±±÷≤●●♂♂♂｡',bytes.fromhex('80a1b1b1a1c0a1c2a1dca1b4a1f1a1f18189a1e1a1'))
    b=('€'*9+t[:8],b'\x80'*9+r[:14])
    return (a,body,tail),(b,body,tail)


def verify():
    from optimize import capacity
    assert AN==b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
    for case,n in zip(test_inputs(),(42,46)):
        a,u,b=case
        q=transfer(a,u,b)
        assert q.repeat=={(0,0):{(0,0):(231,246,258)},(1,0):{(1,0):(184,198,210)}}
        assert q.finish=={(0,0):(1772,1948,2016),(1,0):(1536,1696,1764)}
        if n==42:
            assert q.start=={(0,0):(400,453,463),(1,0):(343,393,403)}
            assert q.zero==(1695,1891,1957) and q.max_block==8
            assert q.price(n)==(9423,10207,10777)
            version=25
        else:
            assert q.start=={(0,0):(242,260,262),(1,0):(314,338,346)}
            assert q.zero==(1666,1836,1900) and q.max_block==12
            assert q.price(n)==(10130,10944,11560)
            version=26
        # The shifted row wins for every n. Its extrapolation to zero
        # agrees with a separate pass without a prescribed interior cut.
        aligned,shifted=(0,0),(1,0)
        assert all(a<b for a,b in zip(add(q.start[shifted],q.finish[shifted]),
                                      add(q.start[aligned],q.finish[aligned])))
        assert q.price(1)==add(q.zero,(184,198,210))
        assert q.price(n)==add(q.zero,(184*n,198*n,210*n))
        text,raw=join(join(a,(u[0]*n,u[1]*n)),b)
        print('Copies',n,'text',len(text),'raw',len(raw),q,flush=True)
        # Independent control with no interior declaration prescribed.
        all_ends,max_block=window((text,raw))
        assert all_ends=={(0,0):q.price(n)} and max_block==q.max_block
        assert all(q.price(n)[int(v>=10)]>capacity(v,'L') for v in range(1,version))
        print('All cuts',all_ends[0,0],'version',version,'L remaining',
              capacity(version,'L')-q.price(n)[1],flush=True)
        assert capacity(version,'L')-q.price(n)[1]==(1 if n==42 else 16)


if __name__=='__main__':
    verify()
