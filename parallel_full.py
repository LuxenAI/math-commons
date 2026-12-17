"""Price fixed-payload parallel-sign examples beyond the optimizer spelling tables.

Use the installed JS decoder for whole segments and C++ from the pinned
source archive for whole ECI blocks. Keep both text offsets at every ECI.
"""
from collections import Counter
import ctypes as c
from functools import lru_cache
import json
from pathlib import Path
from subprocess import check_output

import projection
from projection import AN,HEADER,SET,js,units,floor
from source_eci import library

ZERO = (0,0,0)
FEE = (12,12,12)
INF = (10**9,)*3


def add(a,b):
    return a[0]+b[0],a[1]+b[1],a[2]+b[2]


def relax(row,key,value,node):
    # Preserve a witness for the third component only.
    (a,b,c),old = row.get(key,(INF,None))
    best = min(a,value[0]),min(b,value[1]),min(c,value[2])
    row[key] = best,node if value[2]<c else old


@lru_cache(16384)
def whole(e,data):
    buf = c.create_string_buffer(4*len(data)+8)
    n = c.c_int()
    code = library()(e,data,len(data),0xfffd,3,buf,c.byref(n))
    assert code in (0,1)
    return buf.raw[:n.value].decode('utf8')


def segments(raw,blocks):
    # Send each possible data segment to the installed JS parser.
    queries = set()
    for i,row in enumerate(blocks):
        for edges in row.values():
            for j,e,_ in edges:
                for a in range(i,j):
                    for b in range(a+1,j+1):
                        queries.add((4,e,raw[a:b]))
                        if (b-a)%2==0:
                            for m in (8,13):
                                queries.add((m,0,raw[a:b]))
    req = sorted(queries)
    arg = json.dumps([(m,e,w.hex()) for m,e,w in req]).encode()
    decoder = Path(projection.__file__).with_name('joint_floor.js')
    assignments,outputs = json.loads(check_output(['node',str(decoder)],input=arg))
    assert set(assignments)==SET|{0,1,170}
    return dict(zip(req,outputs,strict=True))


def live_scalar_graph(text,raw):
    # With an ECI anywhere, a prefix before it is Latin-1 in C++.
    # The non-Latin-1 first scalar here forces an initial declaration.
    assert text and raw and ord(text[0])!=raw[0], 'Implicit Latin-1 prefix may be possible'
    assert not set(text)&set('\ufffd\ufeff')
    assert not any(x in raw for x in (b'\xef\xbb\xbf',b'\xfe\xff',b'\xff\xfe'))
    # Give every next C++ scalar a free choice of assignment.
    rows = [{} for _ in range(len(raw)+1)]
    rows[0][0] = {}
    for i,row in enumerate(rows[:-1]):
        table = units(raw[i:i+4])
        for p,edges in row.items():
            if p==len(text):
                continue
            for n,e in table.get(text[p],()):
                assert e not in edges
                edges[e] = i+n
                rows[i+n].setdefault(p+1,{})
    assert len(text) in rows[-1]
    print('Free C++ graph vertices',sum(map(len,rows)),'peak per offset',max(map(len,rows)))
    # Remove dead ends. A successful suffix must reach both endpoints.
    for i in reversed(range(len(raw)+1)):
        for p in list(rows[i]):
            if (i,p)==(len(raw),len(text)):
                continue
            edges = rows[i][p]
            for e,j in list(edges.items()):
                if p+1 not in rows[j]:
                    del edges[e]
            if not edges:
                del rows[i][p]
    print('Surviving vertices',sum(map(len,rows)),'peak',max(map(len,rows)),
          'edges',sum(len(edges) for row in rows for edges in row.values()))
    return rows


def eci_blocks(text,raw,rows):
    # Every nonempty run on the same effective page, of every length.
    blocks = [{} for _ in rows]
    lengths = Counter()
    for i,row in enumerate(rows):
        for p,options in row.items():
            edges = blocks[i][p] = []
            for e in options:
                j,q = i,p
                while e in rows[j][q]:
                    j = rows[j][q][e]
                    q += 1
                    assert whole(e,raw[i:j])==text[p:q]
                    edges.append((j,e,q))
                    lengths[j-i] += 1
    print('Whole ECI blocks',lengths.total(),'longest in bytes',max(lengths))
    return blocks


@lru_cache(16384)
def cpp_native(mode,word):
    for a,b in zip(word[::2],word[1::2],strict=True):
        if mode==8:
            if not (0x40<=b<=0xfc and b!=0x7f and
                    (0x81<=a<=0x9f or a>=0xe0 and 256*a+b<=0xebbf)):
                return False
        elif not (0xa1<=b<=0xfe and (0xa1<=a<=0xaa or 0xb0<=a<=0xfa)):
            return False
    return True


def segment_choices(e,word,answers):
    n = len(word)
    if word.isdigit():
        yield 1,word.decode('ascii'),(10*n+2)//3
    if word[0] in AN and all(x in AN for x in word):
        yield 2,word.decode('ascii'),(11*n+1)//2
    for m in ((4,8,13) if n%2==0 else (4,)):
        if answers is None:
            if m!=4 and not cpp_native(m,word):
                continue
            out = ''
        else:
            out = answers[m,e if m==4 else 0,word]
            if out is None:
                continue
        yield m,out,8*n if m==4 else 13*(n//2)


def lower(text,raw,blocks,answers=None):
    # Initial ECI mandatory. At boundaries p is the C++ scalar count
    # and q is the JavaScript scalar count. The first run of this code
    # uses None to ignore JavaScript constraints entirely.
    dp = [{} for _ in blocks]
    dp[0][0,0,0] = ZERO,None
    for i,row in enumerate(dp):
        for (p,q,kind),(cost,node) in row.items():
            for j,e,r in blocks[i][p]:
                # A hit requires the entire declaration block to be
                # 81 61 and one complete JS segment, not just a substring.
                pivot = (e==20 and raw[i:j]==b'\x81a' and q+1==p and
                         r==p+1 and text[q:r]=='∥‖')
                inside = [{} for _ in range(j-i+1)]
                inside[0][q,kind] = add(cost,FEE),node
                for a in range(i,j):
                    if not inside[a-i]:
                        continue
                    for b in range(a+1,j+1):
                        word = raw[a:b]
                        for m,out,payload in segment_choices(e,word,answers):
                            inc = add(HEADER[m],(payload,)*3)
                            hit = pivot and a==i and b==j and out=='∥'
                            for (k,z),(base,prev) in inside[a-i].items():
                                if answers is None:
                                    end = 0
                                elif text.startswith(out,k):
                                    end = k+len(out)
                                else:
                                    continue
                                state = end,m if hit else z
                                relax(inside[b-i],state,add(base,inc),(prev,e,m,word))
                for (k,z),(value,link) in inside[-1].items():
                    relax(dp[j],(r,k,z),value,link)
    print('Reached ECI-boundary states',sum(map(len,dp)),'peak',max(map(len,dp)))
    finish = len(text),0 if answers is None else len(text)
    return {z:item for (r,k,z),item in dp[-1].items() if (r,k)==finish}


def render(text,raw,tag,rows,out):
    from emit import render as image,stream
    from optimize import capacity
    out.mkdir(exist_ok=True,parents=True)
    for mode,(price,node) in sorted(rows.items()):
        plan = []
        while node:
            node,e,m,w = node
            plan.append((e,m,w))
        plan.reverse()
        assert b''.join(w for e,m,w in plan)==raw
        v = next((v for v in range(27,41) if capacity(v,'L')>=price[-1]),None)
        if v is None:
            continue
        assert len(stream(v,plan))==price[-1]
        png = image(text,raw,'L',v,plan)
        name = tag+'-'+{0:'without',4:'byte',8:'kanji'}[mode]
        (out/(name+'.png')).write_bytes(png)
        (out/(name+'.txt')).write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in plan))
        print(name,'wide bits',price[-1],'v',v,'L verified',flush=True)
    (out/(tag+'-input.txt')).write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')


def verify(text,raw,tag,out=None):
    assert text.count('∥')==1 and raw.count(b'\x81a')==1
    print('Input',tag,'scalars',len(text),'bytes',len(raw))
    assert js(text,raw)['implicit'] is None
    print('No JavaScript implicit path')
    projected = tuple(floor(text,raw,b) for b in range(3))
    print('Existing projection',projected)
    blocks = eci_blocks(text,raw,live_scalar_graph(text,raw))
    cpp = lower(text,raw,blocks)[0][0]
    print('C++ with at least one ECI',cpp,flush=True)
    answers = segments(raw,blocks)
    print('Distinct JavaScript segments',len(answers))
    rows = lower(text,raw,blocks,answers)
    for mode,(price,_) in sorted(rows.items()):
        print('ECI 20 parallel block',mode or 'absent','full lower bound',price,flush=True)
    full = tuple(map(min,zip(*(value for value,node in rows.values()),strict=True)))
    assert all(a<=b<=c for a,b,c in zip(cpp,projected,full,strict=True))
    if out:
        render(text,raw,tag,rows,out)
    return {m:v for m,(v,link) in rows.items()}


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser()
    cli.add_argument('inputs',type=Path,nargs='*')
    cli.add_argument('--base',action='store_true',help='Include the input without a connector')
    cli.add_argument('--images',type=Path,help='Save witnesses for wide count bands')
    args = cli.parse_args()
    if not __debug__:
        raise RuntimeError('Enable assertions')
    if args.inputs:
        for i,path in enumerate(args.inputs):
            t,h = path.read_text(encoding='utf8').split('\n')[:2]
            verify(t,bytes.fromhex(h),f'{i}-{path.stem}',args.images)
    else:
        source = Path('out/parallel-word')
        for tag,path in [('tight',source),('repeat',source/'repeat')]:
            t,h = (path/'input.txt').read_text(encoding='utf8').split('\n')[:2]
            verify(t,bytes.fromhex(h),tag,args.images)
    if args.base:
        from parallel_example import example
        verify(*example('base'),'base',args.images)
