"""Reverse scalar scan, direct QR parser, and end-to-start ECI minimization."""
from collections import Counter,defaultdict
from functools import cache
import json
from pathlib import Path
from subprocess import check_output
from source_eci import single

ECIS = (*range(14),*range(15,19),*range(20,31),170)
NORMAL = {0:2,1:3,170:27}
AN = b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
WIDTH = {1:10,2:9,4:8,8:8,13:8}
INF = (10**9,)*3



def native(m):
    # Include all 13-bit codes, even reserved combinations, for this test.
    maps = {}
    for z in range(8192):
        k,x = divmod(z,192 if m==8 else 96)
        joint = 256*k+x
        if m==8:
            raw = joint+(0x8140 if joint<0x1f00 else 0xc140)
        else:
            raw = joint+(0xa1a1 if joint<0xa00 else 0xa6a1)
        assert raw not in maps
        maps[raw.to_bytes(2,'big')] = z
    return maps


NATIVE = {m:native(m) for m in (8,13)}


def prefix(t,r):
    assert t[0] in 'طظ' and r[:2]==t[0].encode()
    if t[0]=='ظ':
        assert r[2]!=0xb7
    if r[2]!=0xb7:
        # No short C++ contradiction is assumed for the unpumped inputs.
        from projection import js
        assert js(t,r)['implicit'] is None
        return
    assert r[2:4] in NATIVE[13]
    assert r[0]>127 and r[:2] not in NATIVE[8]
    assert single(32,r[:2])=='胤'
    # The unknown Byte fallback is common to every unmarked Byte segment.
    ok = [(p,n) for p in (3,20,26) for n in range(1,5) if single(p,r[:n])==t[0]]
    assert ok==[(26,2)]
    assert r[2]>127 and r[2:4] not in NATIVE[8]
    assert single(32,r[2:4]) and single(32,r[2:4])!=t[1]
    assert all(single(26,r[2:2+n])!=t[1] for n in range(1,5))
    assert single(3,r[:1])=='Ø'


@cache
def endings(word):
    found=defaultdict(list)
    for e in ECIS:
        for n in range(1,len(word)+1):
            c = single(NORMAL.get(e,e),word[-n:])
            if c:
                found[c].append((e,n))
    return found


def backward(t,r):
    # Keep every reverse endpoint, even if the prefix is impossible.
    rows = [defaultdict(list) for _ in range(len(r)+1)]
    rows[-1][len(t)] = []
    for j in range(len(r),0,-1):
        inverse = endings(r[max(0,j-4):j])
        for p in rows[j]:
            if not p:
                continue
            for e,n in inverse[t[p-1]]:
                rows[j][p].append((e,j-n))
                rows[j-n][p-1]
    live = [set() for _ in rows]
    live[0].add(0)
    for j in range(1,len(rows)):
        for p,options in rows[j].items():
            reachable = [(e,i) for e,i in options if p-1 in live[i]]
            rows[j][p] = reachable
            if reachable:
                live[j].add(p)
    blocks = {}
    for j,positions in enumerate(live):
        for p in positions:
            ret = []
            # Trace preceding scalars until the declaration changes.
            todo = [(i,p-1,e) for e,i in rows[j][p]]
            while todo:
                i,k,e = todo.pop()
                ret.append((i,k,e))
                todo.extend((ix,k-1,e) for ex,ix in rows[i][k] if ex==e)
            blocks[j,p] = ret
    return blocks


@cache
def segments(e,word):
    ret = [(4,e,word)]
    if word.isdigit():
        ret.append((1,3,bytes(x-48 for x in word)))
    if all(x in AN for x in word):
        ret.append((2,3,bytes(AN.index(x) for x in word)))
    if len(word)%2==0:
        pairs = [word[k:k+2] for k in range(0,len(word),2)]
        for m,table in NATIVE.items():
            if all(w in table for w in pairs):
                ret.append((m,3,tuple(table[w] for w in pairs)))
    return tuple(ret)


def prepare(cases):
    req = set()
    for t,r,blocks in cases.values():
        for (j,p),choices in blocks.items():
            for i,k,e in choices:
                for a in range(i,j):
                    for b in range(a+1,j+1):
                        req.update(segments(e,r[a:b]))
    queries = sorted(req)
    raw = json.dumps([(m,e,list(w)) for m,e,w in queries]).encode()
    js = Path(__file__).with_suffix('.js')
    valid,outputs = json.loads(check_output(['node',str(js)],input=raw))
    assert tuple(valid)==ECIS
    result = {}
    for (m,e,w),out in zip(queries,outputs,strict=True):
        if out is None:
            continue
        n = len(w)
        data = {1:(10*n+2)//3,2:(11*n+1)//2,4:8*n,8:13*n,13:13*n}[m]
        base = data+4+WIDTH[m]+4*(m==13)
        result[m,e,w] = (out,(base,base+(8 if m==4 else 2),base+(8 if m==4 else 4)))
    print('Direct JS full bit streams',len(req),'valid ECI labels',len(valid),flush=True)
    return result


def offer(row,key,base,delta):
    before = row.get(key,INF)
    row[key] = tuple(min(old,x+y) for old,x,y in zip(before,base,delta,strict=True))


def solve(t,r,blocks,valid):
    assert t.count('∥')==r.count(b'\x81a')==1
    pivot = r.index(b'\x81a')
    q0 = t.index('∥')
    states = [{} for _ in range(len(r)+1)]
    states[-1][len(t),len(t),0] = (0,0,0)
    for j in reversed(range(1,len(r)+1)):
        for (p,q,kind),value in states[j].items():
            for i,k,e in blocks[j,p]:
                layer = [dict() for _ in range(j-i+1)]
                layer[-1][q,kind] = value
                for b in range(j,i,-1):
                    if not layer[b-i]:
                        continue
                    for a in range(i,b):
                        for code in segments(e,r[a:b]):
                            if code not in valid:
                                continue
                            out,cost = valid[code]
                            for (until,z),price in layer[b-i].items():
                                start=until-len(out)
                                if start<0 or t[start:until]!=out:
                                    continue
                                # Price by the declaration and segment position,
                                # followed by a check of both text coordinates.
                                hit = e==20 and i==a==pivot and j==b==pivot+2
                                if hit:
                                    assert code[0] in (4,8) and out=='∥'
                                    assert (start,until,k,p)==(q0,q0+1,q0+1,q0+2)
                                offer(layer[a-i],(start,code[0] if hit else z),price,cost)
                fee = 12 if e<128 else 20
                for (u,z),x in layer[0].items():
                    offer(states[i],(k,u,z),x,(fee,)*3)
    return {m:states[0][0,0,m] for m in (0,4,8)}


def verify(root):
    saved = json.loads((root/'prices.json').read_text())
    cases = {}
    for tag in saved:
        t,h = (root/f'{tag}-input.txt').read_text().split('\n')[:2]
        r = bytes.fromhex(h)
        prefix(t,r)
        cases[tag] = t,r,backward(t,r)
    valid = prepare(cases)
    for tag,(t,r,blocks) in cases.items():
        labels = Counter(e for options in blocks.values() for i,k,e in options)
        values = solve(t,r,blocks,valid)
        assert list(values.values())==[tuple(v) for v in saved[tag]['bounds'].values()]
        print(tag,'blocks',labels.total(),'alias blocks',*(labels[e] for e in NORMAL),values,flush=True)
    print('Checked all',len(saved)*9,'prices for',root,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for tag in ('nine','ten'):
        verify(Path('out/parallel-'+tag))
