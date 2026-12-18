"""Sharp 64-scalar bound when the marked core also reaches a lead of two."""
from itertools import groupby
from pathlib import Path

from core_bytes import audit, decode
from core_floor import END, MARK, Graph, boundaries, js, key, labels
from core_order import moves, shortest
from emit import render, stream
from joint_floor import whole
from queue_cost import read


def flagged(g, starts, limit, reverse, prefixes=None, peak=2):
    # The last byte records whether a queue of length at least peak
    # occurred on this particular half of a path.
    row = {key(0,b'',s)+b'\0' for s in starts}
    seen = set()
    for i in range(limit+1):
        row.difference_update(seen)
        seen.update(row)
        if i%5==0 or i==limit:
            print('Reverse' if reverse else 'Forward',i,'reached',len(seen),flush=True)
        if i==limit:
            return seen
        nxt = set()
        left = limit-i-1
        for z in row:
            for _,state in moves(g,decode(z[:-1]),reverse,True):
                queue = state[2]
                if prefixes is not None and len(queue)>left and queue[left:] not in prefixes:
                    continue
                flag = b'\1' if z[-1] or len(queue)>=peak else b'\0'
                nxt.add(key(*state)+flag)
        row = nxt


def exclude(g, source, target, left, right, counts, peak=2):
    back = flagged(g,target,right,True,peak=peak)
    g.suffix.cache_clear()
    prefixes = set()
    for k in back:
        q = decode(k[:-1])[2]
        prefixes.update(q[:i] for i in range(len(q)+1))
    front = flagged(g,source,left,False,prefixes,peak=peak)
    assert (len(front),len(back),len(prefixes))==counts
    for k in front:
        assert k[:-1]+b'\1' not in back
        if k[-1]:
            assert k[:-1]+b'\0' not in back
    print('No flagged contact through',left+right,'steps')


def witness():
    rows = Path(__file__).with_name('core_gap.txt').read_text(encoding='utf8').splitlines()
    path = [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (row.split() for row in rows)]
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(text)==64 and len(raw)==127
    for row,(_,scalar) in zip(path,js([(m,e,w) for c,e,m,w in path]),strict=True):
        assert row[0]==scalar

    # Reconstruct both readers at every word boundary. Verify each
    # complete assignment independently of these incremental steps.
    done = ''
    lead = []
    marked = []
    i = 0
    for e,items in groupby(path,key=lambda row:row[1]):
        block = list(items)
        if block==[MARK]:
            marked.append((i,len(done)-i))
        p = b''
        before = done
        for c,_,m,w in block:
            emitted,p = read(e,p,w)
            done += emitted
            i += 1
            assert text.startswith(done)
            lead.append(len(done)-i)
            assert p or lead[-1] or i==len(text)
        assert not p and done==before+whole(e,b''.join(row[-1] for row in block))
    assert done==text and min(lead)==0 and max(lead)==2
    assert marked==[(8,1),(38,2)]
    groups = groupby(path,key=lambda row:row[1:3])
    segments = [(e,m,b''.join(row[-1] for row in words)) for (e,m),words in groups]
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segments]))==text
    prices = [len(stream(v,segments)) for v in (1,10,27)]
    assert prices==[1884,1994,2072]
    png = render(text,raw,'L',10,segments)
    out = Path('out/core-gap')
    out.mkdir(exist_ok=True,parents=True)
    (out/'witness.png').write_bytes(png)
    (out/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (out/'segments.txt').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segments))
    print('64 scalars, 127 bytes, peak lead 2, prices',prices,'verified 10-L')
    print('Marked offsets and leads',marked,'completed leads',''.join(map(str,lead)))


def verify():
    data = labels()
    boundaries(*data)
    g = Graph(*data)
    audit(g)
    shortest(g,True)
    exclude(g,'±','∥',11,11,(2441,581,801))
    exclude(g,'‖',END,25,26,(3993378,3522103,5439111))
    assert min(1+23+1+37+3,1+7+1+52+3)==64
    print('A marked core reaching lead two needs at least 64 scalars.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    witness()
    verify()
