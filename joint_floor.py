"""Two-reader lower bounds with exact segment and ECI-block decoding.

See JOINT_FLOOR.md. No optimizer or proposed segmentation is consulted.
"""
import ctypes as c
from functools import cache, lru_cache
import json
from pathlib import Path
from subprocess import check_output

from orbit import example
from projection import AN, HEADER, SET, units
from source_eci import library

INF=(10**9,)*3
ZERO=(0,)*3
FEE=(12,)*3


def add(v,w):
    return tuple(a+b for a,b in zip(v,w))


def relax(row,key,price):
    row[key]=tuple(map(min,row.get(key,INF),price))


@lru_cache(2048)
def whole(e,data):
    """Exact C++ conversion for the entire declared block."""
    buf=c.create_string_buffer(4*len(data)+8)
    n=c.c_int()
    code=library()(e,data,len(data),0xfffd,3,buf,c.byref(n))
    assert code in (0,1)
    return buf.raw[:n.value].decode('utf8')


def root(t,r):
    assert t[0]=='€' and r[0]==0x80
    # First byte is necessarily Byte. With no ECI its possible C++
    # guesses are 3, 20 and 26. Before any future ECI only 3 applies.
    first=units(r[:4])[t[0]]
    assert set(first)=={(1,21),(1,23),(1,24)}


def seam(t,r,incoming,length,size):
    """Force a declaration at offset length, before the next body."""
    assert len(r)>=length+4 and len(t)>=size+2
    live=[set() for _ in range(length+1)]
    live[0]={(x,0) for x in incoming}
    for i in range(length):
        for x,_ in live[i]:
            assert x<len(t)
            for n,e in units(r[i:i+4]).get(t[x],()):
                assert i+n<=length
                live[i+n].add((x+1,e))
    assert live[-1]=={(size,20),(size+1,20)}
    for x,_ in live[-1]:
        assert units(r[length:length+4])[t[x]]==[(2,29)]


def blocks(t,r,starts,open_end):
    """C++ block edges keyed by raw offset and C++ text offset."""
    rows=[{} for _ in range(len(r)+1)]
    for x in starts:
        rows[0][x]=[]
    for i,row in enumerate(rows[:-1]):
        if not row:
            continue
        for j in range(i+1,len(r)+1):
            for e in SET:
                out=whole(e,r[i:j])
                assert out
                for x,edges in row.items():
                    if open_end and len(out)>len(t)-x:
                        assert not out.startswith(t[x:])
                    if t.startswith(out,x):
                        p=x+len(out)
                        edges.append((j,e,p))
                        rows[j].setdefault(p,[])
    return rows


def segments(r,rows):
    """Decode every possible JS data segment inside every C++ block."""
    assert not set(AN)&set(r)
    queries=set()
    for i,row in enumerate(rows):
        for edges in row.values():
            for j,e,_ in edges:
                for u in range(i,j):
                    for v in range(u+1,j+1):
                        queries.add((4,e,r[u:v]))
                        if (v-u)%2==0:
                            for m in (8,13):
                                queries.add((m,0,r[u:v]))
    req=sorted(queries)
    arg=json.dumps([(m,e,data.hex()) for m,e,data in req]).encode()
    js=Path(__file__).with_suffix('.js')
    labels,answer=json.loads(check_output(['node',str(js)],input=arg))
    assert set(labels)==SET|{0,1,170}
    return dict(zip(req,answer,strict=True))


def pass_window(t,r,starts,open_end=False):
    """Pass a raw window between prescribed declaration cuts.

    Each starting C++ offset gets a distinct row. JS starts at zero.
    A result maps final C++ and JS offsets to three independent bounds.
    """
    rows=blocks(t,r,starts,open_end)
    decode=segments(r,rows)

    @cache
    def inside(i,j,e,y):
        dp=[{} for _ in range(j-i+1)]
        dp[0][y]=FEE
        for u in range(i,j):
            if not dp[u-i]:
                continue
            for v in range(u+1,j+1):
                for m in ((4,8,13) if (v-u)%2==0 else (4,)):
                    out=decode[m,e if m==4 else 0,r[u:v]]
                    if out is None:
                        continue
                    body=8*(v-u) if m==4 else 13*((v-u)//2)
                    bits=add(HEADER[m],(body,)*3)
                    for pos,price in dp[u-i].items():
                        if open_end and len(out)>len(t)-pos:
                            # No edge was lost by stopping at the known text.
                            assert not out.startswith(t[pos:])
                        if t.startswith(out,pos):
                            relax(dp[v-i],pos+len(out),add(price,bits))
        return dp[-1]

    ans={}
    for x0 in starts:
        dp=[{} for _ in rows]
        dp[0][x0,0]=ZERO
        for i,row in enumerate(dp):
            for (x,y),cost in row.items():
                for j,e,p in rows[i][x]:
                    for q,bits in inside(i,j,e,y).items():
                        relax(dp[j],(p,q),add(cost,bits))
        ans[x0]=dp[-1]
    return ans


@cache
def transfers():
    """Compute the two diagonal transition costs and terminal costs."""
    t0,r0=example(0)
    t1,r1=example(1)
    head,body,tail=t1[:8],t1[8:14],t1[14:]
    a,u,b=r1[:14],r1[14:26],r1[26:]
    for n in (0,1,2,17,34,45,49):
        assert example(n)==(head+body*n+tail,a+u*n+b)
    assert '\ufffd' not in t1
    assert all(marker not in r0+r1+a+u*2+b for marker in
               (bytes.fromhex(s) for s in ('efbbbf','feff','fffe')))
    assert whole(26,b'\xef\xbb\xbf')=='\ufeff'
    root(t1,r1)
    seam(head+body,a+u,[0],14,8)
    seam(body*2,u*2,[0,1],12,6)
    first=pass_window(head+body,a,[0],True)[0]
    loop=pass_window(body*2,u,[0,1],True)
    last=pass_window(body+tail,u+b,[0,1])
    finish=(len(body+tail),)*2
    end={x:row[finish] for x,row in last.items()}
    base=pass_window(t0,r0,[0])[0][len(t0),len(t0)]
    assert first=={(8,8):(170,188,190),(9,8):(242,266,274)}
    assert loop=={0:{(6,6):(231,246,258)},1:{(7,6):(184,198,210)}}
    assert end=={0:(851,902,932),1:(1068,1140,1194)}
    assert base==(796,850,870)
    return base,first,loop,end


def bounds(n):
    if not isinstance(n,int) or n<0:
        raise ValueError('Nonnegative integer expected')
    base,first,loop,end=transfers()
    if not n:
        return base
    def route(k):
        edge=loop[k][6+k,6]
        extra=tuple((n-1)*d for d in edge)
        return add(add(first[8+k,8],extra),end[k])
    return tuple(map(min,route(0),route(1)))


def verify():
    base,first,loop,end=transfers()
    print('Head',first)
    print('One non-final repetition', loop)
    print('Final repetition and tail',end)
    print('Zero repetitions',base)
    t,r=example(2)
    direct=pass_window(t,r,[0])[0][len(t),len(t)]
    assert direct==bounds(2)
    print('Two repetitions without prescribed cuts',direct)
    for n in (1,7,8,9,17,34,45,49):
        values=bounds(n)
        aligned=(790+231*n,844+246*n,864+258*n)
        shifted=(1126+184*n,1208+198*n,1258+210*n)
        assert values==tuple(map(min,aligned,shifted))
        assert tuple(b<a for a,b in zip(aligned,shifted))==(n>=8,n>=8,n>=9)
        print(n,values)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
