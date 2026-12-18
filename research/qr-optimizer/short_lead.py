"""Shortest strict savings involving completed lead two or greater."""
from collections import defaultdict, deque
from pathlib import Path
from struct import Struct
from subprocess import run

from block_floor import catalogue, native
from cuts import factors
from earliest_dp import INF, copy, copyable, graph
from joint_floor import whole
from mappings import units
import multi_lead
from optimize import HEADER, band_of, capacity, certify, offers, solve
from paired import declared, first, js_options
from projection import SET, js, units as cpp_units
from queue_cost import read
from transfer_floor import window

ROOT = Path(__file__).resolve().parent
TMP = ROOT/'.tmp'/'depth'
OUT = ROOT/'out'/'short-lead'
INITIAL = 0,'±'
END = 0,''
SCANS = ((2,30,31,61,(-34,-22,-30)),(3,27,32,55,(-14,-18,-34)))
CASES = (
    (2,'M',13,12,
     '”±腽ы№ы∮ы±ы÷ы≤ы●ы♂ы■ы←ы∩ы℃ы⊥ы￥ы膏ыｸ焙査捱査泗趸辛寸遨寸穴猊筵筵倡飧綬軸躲ｶ羝嘶驼邯漯崖豈比亥',
     'a1b1817debf0eba1edeba1d3eba1c0eba1c2eba1dceba1f1eba1e1eba1f6eba1fbeba1c9eba1'
     'e6eba1cdeb818febb8e0848db8b1ba8db8dedf8db8e3f4f5bb9068e5afb8e7a9b4e78c8ae2a5'
     'e2a5f3db98e7e2b88ef88eb2b6e3b6e3b69a7ccdd5baaae4f0d1c2e6af94e4baa5',
     (2095,2326,2398),(2092,2306,2384)),
    (2,'M',13,12,
     '”±腽ы№ы∮ы±ы÷ы≤ы●ы♂ы■ы←ы∩ы℃ы⊥ы￥ы膏ыｸ焙査捱査泗趸辛寸遨寸穴猊筵倡飧綬軸躲ｶ羝嘶驼邯漯漯崖豈比亥',
     'a1b1817debf0eba1edeba1d3eba1c0eba1c2fba1dcfba1f1eba1e1fba1f6fba1fbeba1c9eba1'
     'e6eba1cdfb818febb8e0848db8b1ba8db8dedf8db8e3f4f5bb9068a46fe7a9b4e78c8ae2a5f3'
     'db98e7e2b88ef88eb2b6e3b6e3b69a7ccdd5baaabaaae4f0d1c2e6af94e4baa5',
     (2092,2327,2397),(2092,2319,2395)),
    (3,'Q',15,14,
     '”±±÷膀°т‘γ蒄腥菁蒄觫釜鮟取釜黎折黎粮黎襄ﾀ靠蠡蕞蠡鄙蠡捻蠡瓔謇帑扛俸俸暮闩翡翡醵醵囑骖跟跟躲ｶ羝嘶驼邯漯崖豈比亥',
     'a1b1b1a1c08180b0f2a1e38484816583c1e89284e448ddbce4d5f6a2e9879ce9bb8ee68a98e9'
     'bb8ed5dbbea4c1b8c0e8cfe5c0bfbfc4f9dea9c4f9b1c9c4f9c4ede5c0e0fbe6899be4bfb8e4'
     'bfb8d9ba95e9e3c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab6e3b6e3b69a7ccdd5baaae4f0d1'
     'c2e6af94e4baa5',
     (1926,2100,2162),(1904,2076,2152)))


def distances(cap,side):
    """Pack states and distance pairs as integers for the large tables."""
    record = Struct('<'+'H'*(3+cap))
    result = {}
    for prefix,d,m,*word in record.iter_unpack((TMP/f'{side}.bin').read_bytes()):
        key = prefix
        for c in reversed(word):
            key = (key<<16)|c
        result[key] = 1000*m+d
    return result


def pack(v,cap):
    key,q = v
    assert len(q)<=cap
    for c in reversed(q.ljust(cap,'\0')):
        key = (key<<16)|ord(c)
    return key


def unpack(key,cap):
    word = ''.join(chr((key>>(i*16))&65535) for i in range(cap))
    return key>>(cap*16),word.rstrip('\0')


def index(data,reverse):
    positions = defaultdict(list)
    record = multi_lead.RECORD
    for i,(p,r,c,s,t,*_) in enumerate(record.iter_unpack(data)):
        key = r+(s<<16)+(t<<32) if reverse else p+(c<<16)
        positions[key].append(i*record.size)
    return positions


def neighbors(v,reverse,data,positions):
    p,q = v
    if not p and len(q)>=2:
        if reverse:
            yield (0,q[-1]+q[:-1]),(q[-1],0,0)
        else:
            yield (0,q[1:]+q[0]),(q[0],0,0)
    if reverse:
        keys = [p]
        if q:
            keys.append(p+(ord(q[-1])<<16))
        if len(q)>=2:
            keys.append(p+(ord(q[-2])<<16)+(ord(q[-1])<<32))
    else:
        keys = [p+(ord(q[0])<<16 if q else 0)]
    for key in keys:
        for i in positions.get(key,()):
            a,b,c,s,t,e,m,_,_ = multi_lead.RECORD.unpack_from(data,i)
            take = chr(c) if c else ''
            give = (chr(s) if s else '')+(chr(t) if t else '')
            if reverse:
                remain = q[:len(q)-len(give)]
                if take or not remain:
                    yield (a,take+remain),(take,e,m)
            else:
                yield (b,q[len(take):]+give),(take,e,m)


def corridor(cap,left,right):
    """Recover every directed edge on a possible walk via a common key."""
    forward = distances(cap,'forward')
    backward = distances(cap,'reverse')
    common = set()
    for key in forward.keys()&backward.keys():
        if forward[key]//1000<=left or backward[key]//1000<=right:
            state = unpack(key,cap)
            assert pack(state,cap)==key
            common.add(state)
    data = (TMP/'lead-actions.bin').read_bytes()
    edges = defaultdict(set)
    for reverse,dist,limit in ((True,forward,left),(False,backward,right)):
        positions = index(data,reverse)
        budget = {v:limit for v in common}
        todo = deque(common)
        while todo:
            v = todo.popleft()
            rest = budget[v]-1
            for u,action in neighbors(v,reverse,data,positions):
                if len(u[1])>cap or dist.get(pack(u,cap),999)%1000>rest:
                    continue
                a,b = (u,v) if reverse else (v,u)
                edges[a].add((b,action))
                if budget.get(u,-1)<rest:
                    budget[u] = rest
                    todo.append(u)
        del positions
    size = len(common),sum(map(len,edges.values()))
    assert size=={(2,30,31):(1,92),(3,27,32):(11,645),(3,49,60):(5,1369)}[cap,left,right]
    print('Lead cap',cap,'flagged contacts',size[0],'edges',size[1])
    return edges


def words(edges):
    """Expand every retained move to its actual JS label and raw spelling."""
    out = defaultdict(set)
    def rotation(v,u,c):
        for e,w in units(c).items():
            if read(e,b'',w)==(c,b''):
                out[v].add((u,c,e,4,w))
    for v,row in edges.items():
        for u,(c,e,m) in row:
            assert c and not c.isascii()
            if m==0:
                rotation(v,u,c)
            else:
                w = units(c)[e] if m==4 else dict(native(c))[m]
                out[v].add((u,c,e,m,w))
    for c,m in (('豈',8),('姣',13)):
        out[0,c].add(((7000,'比'),c,26,m,b'\xe6\xaf'))
    out[7000,'比'].add(((7001,'亥'),'比',26,8,b'\x94\xe4'))
    out[7001,'亥'].add((END,'亥',26,13,b'\xba\xa5'))
    for v in list(out):
        p,q = v
        if p or len(q)!=1:
            continue
        # Restore even the rotations that were omitted by the distance search.
        rotation(v,v,q)
        for m,w in native(q):
            for e in SET:
                if whole(e,w)==q:
                    out[v].add((v,q,e,m,w))
    assert all(c!='\ufeff' and copyable(c,w) for row in out.values() for _,c,_,_,w in row)
    return out


def gaps(edges,cap,raw=False):
    first = None
    result = []
    for b in range(3):
        x,h = copy(((0,0,0),),'”',b'\xa1\xb1',b)
        y = 25+HEADER[13][b]
        rows = [{} for _ in range(cap+1)]
        rows[2 if raw else 1][INITIAL,15,13,h,False] = x-y
        seen,ends = {},{}
        for length,row in enumerate(rows):
            for state,score in row.items():
                if seen.get(state,-INF)>=score:
                    continue
                seen[state] = score
                v,a,old,h,multi = state
                if v==END:
                    if multi:
                        ends[length] = max(ends.get(length,-INF),score)
                    continue
                for u,c,e,m,w in edges.get(v,()):
                    n = length+(len(w) if raw else 1)
                    if n>cap:
                        continue
                    new = rows[n]
                    body = 8*len(w) if m==4 else 13
                    pay = body+12*(a!=e)+HEADER[m][b]*((a,old)!=(e,m))
                    add,next_row = copy(h,c,w,b)
                    key = u,e,m,next_row,multi or len(u[1])>=2
                    new[key] = max(new.get(key,-INF),score+add-pay)
            row.clear()
        if first is None:
            first = min(ends)
        assert first==min(ends)
        def full(limit):
            return max(d+12*min(2,limit-n) for n,d in ends.items() if n<=limit)
        if raw:
            assert full(107)==(-34,-22,-30)[b]
        result.append(full(cap))
        print('Band',b,'lengths and gaps',sorted(ends.items()))
    return first,tuple(result)


def reductions():
    for c,m,w in catalogue():
        for e in SET:
            if whole(e,w)==c:
                assert (e,m) in offers(c,True)[w] and e not in (15,26)
    start,_,tail = graph(0,33,'scalars')
    assert start+tail[15,13,b'','±']==33
    start,_,tail = graph(0,63,'bytes')
    assert start+tail[15,13,b'','±']==63


def potential(raw):
    """Recheck all reweighted lengths independently of the C++ search."""
    source = ROOT/('raw_potential.txt' if raw else 'depth_potential.txt')
    table = [0]*(65536+1131)
    for line in source.read_text().splitlines():
        k,d = map(int,line.split())
        assert 0<k<len(table) and k!=65536 and not table[k] and d
        table[k] = d
    unit = 16 if raw else 24
    seed = 32 if raw else 24
    start = seed+table[ord('±')]
    tails = [3*seed-table[ord(c)] for c in '豈姣']
    assert 0<start<=(688 if raw else 586) and min(tails)>0
    assert max(tails)<=(1039 if raw else 829)
    shortest,longest,count = INF,0,0
    for p,r,c,s,t,_,mode,body,_ in multi_lead.RECORD.iter_unpack((TMP/'lead-actions.bin').read_bytes()):
        n = 1+int(raw and (mode in (8,13) or (mode==4 and body>8)))
        delta = table[s]+table[t]+table[65536+r]-table[c]-table[65536+p]
        length = unit*n+delta
        assert 1<=length<=255
        shortest = min(shortest,length)
        longest = max(longest,length)
        count += 1
    assert count==1203932
    print('Bytes' if raw else 'Scalars','reweighted edges',count,'range',shortest,longest,
          'start',start,'tails',tails)



def check_cap(binary,cap,left,right,n,want):
    run([binary,str(left),str(right),'lead',TMP,'cap',str(cap)],check=True)
    assert n+33>left+right
    result = gaps(words(corridor(cap,left,right)),left+right)
    print('Lead cap',cap,'minimum interval length and full gap bounds',result,flush=True)
    assert result==(n,want)


def byte_bounds(binary):
    left,right = 49,60
    assert left+right-1==108 and 106+63>108
    run([binary,str(left),str(right),'lead-bytes',TMP,'cap','3'],check=True)
    result = gaps(words(corridor(3,left,right)),108,True)
    print('Through 108 bytes, minimum and full gaps',result,flush=True)
    assert result==(106,(-6,8,2))
    assert 688+1039+1==108*16
    run([binary,'688','1039','lead-bytes',TMP,'exclude',ROOT/'raw_potential.txt'],check=True)


def exclude():
    TMP.mkdir(exist_ok=True,parents=True)
    binary = TMP/'depth'
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         ROOT/'multi_lead.cpp','-o',binary],check=True)
    reductions()
    potential(False)
    potential(True)
    for scan in SCANS:
        check_cap(binary,*scan)
    assert 586+829+1==59*24
    run([binary,'586','829','lead',TMP,'exclude',ROOT/'depth_potential.txt'],check=True)
    byte_bounds(binary)


def expanded(chain,band):
    """An independent last-segment minimization on a fixed factorization."""
    rows = [{0:0}]
    for end in range(1,len(chain)+1):
        price = {}
        active = set(chain[end-1][1])
        size = 0
        for i in reversed(range(end)):
            w,options = chain[i]
            active.intersection_update(options)
            if not active:
                break
            size += len(w)
            for e,m in active:
                if not e:
                    continue
                opening = min(d+12*(a!=e) for a,d in rows[i].items())
                body = 8*size if m==4 else 13*(end-i)
                price[e] = min(price.get(e,INF),opening+HEADER[m][band]+body)
        rows.append(price)
    return min(rows[-1].values())


def peak(text,plan):
    i,q,p,prev = 0,'',b'',None
    largest = 0
    for e,m,w in plan.segments:
        assert not p or e==prev
        while w:
            c = text[i]
            byte,native_modes = js_options(c)
            x = byte[e] if m==4 else dict(native_modes)[m]
            assert w.startswith(x)
            t,p = read(e,p,x)
            assert (q+t).startswith(c)
            q = (q+t)[1:]
            largest = max(largest,len(q))
            w = w[len(x):]
            i += 1
            prev = e
    assert i==len(text) and not p and not q
    return largest


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    for h,level,a,b,text,data,x,y in CASES:
        raw = bytes.fromhex(data)
        short = len(raw)==108
        assert len(text)=={2:62,3:60}[h] and (short or len(raw)=={2:109,3:121}[h])
        assert js(text,raw)['implicit'] is None
        assert (1,3) not in cpp_units(raw[:4])[text[0]]
        [(guess,chain)] = factors(text,raw,True)
        assert not guess
        assert x==tuple(expanded(chain,i) for i in range(3))
        assert x==tuple(solve(text,raw,i).bits for i in range(3))
        plans = [declared(text,raw,i) for i in range(3)]
        assert y==tuple(z.bits for z in plans)
        assert tuple(peak(text,z) for z in plans)==((0,2,2) if short else (h,h,h))
        ends,largest = window((text,raw))
        assert ends=={(0,0):y}
        print('Lead',h,len(text),'scalars',len(raw),'bytes',x,y,'largest block',largest)
        for name,emit,want,prices in (('previous',certify,a,x),('paired',first,b,y)):
            v,plan,png = emit(text,raw,level)
            assert v==want and prices[band_of(v)]==plan.bits<=capacity(v,level)
            assert all(prices[band_of(i)]>capacity(i,level) for i in range(1,v))
            if name=='paired':
                assert peak(text,plan)==h
                if short:
                    assert capacity(v,level)-plan.bits==1
            file = OUT/f'{108 if short else h}-{level}-{name}'
            file.with_suffix('.png').write_bytes(png)
            file.with_suffix('.txt').write_text(text+'\n'+data+'\n'+''.join(
                f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments))
            print(level,name,v,plan.bits,'both readers',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    exclude()
    witnesses()
