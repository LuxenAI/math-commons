"""Cross-check the two directions for each kind of noncopying step."""
from collections import Counter, defaultdict

from block_floor import catalogue
from optimize import AN
from projection import SET
from queue_cost import empty_lead, inactive, leads, read, spells, successors
from queue_meet import Predecessors


def verify(write=None):
    back = Predecessors()
    entries = catalogue()
    first = defaultdict(list)
    for c,m,x in entries:
        first[x[0]].append((c,m,x))
    active = {c for c,m,x in entries}|set(AN)
    counts = Counter()

    def clear():
        back.suffix.cache_clear()
        successors.cache_clear()

    def audit(e,r,c,m,x):
        z = read(e,r,x)
        if z is None:
            return
        t,p = z
        if not p and not r and t==c:
            if write and m in (8,13):
                write(e,r,p,c,t,m,13)
            return
        delta = sum(map(inactive,t))-inactive(c)
        if delta!=int(bool(p) and e==20)-int(bool(r) and e==20):
            return
        assert not (inactive(c) and not r)
        assert (e,m,r,c) in back.suffix(e if p else 0,p,t),(e,r,c,m,x,z)
        assert (e,m,p,t) in successors(e if r else 0,r,c),(e,r,c,m,x,z)
        if write:
            body = 13
            if m==4:
                body = min(16,len(x)*8)
            elif m==2:
                body = 3 if c.isdigit() else 5
            write(e,r,p,c,t,m,body)
        counts[e if r else 0]+=1

    for e in sorted(SET):
        for c,m,x in entries:
            audit(e,b'',c,m,x)
    for c in AN:
        audit(25,b'',c,2,c.encode())
    clear()

    # Every shifted 20 input, including all possible ASCII and halfwidth units.
    for a in sorted(leads()):
        r = bytes([a])
        for c in sorted(active|{chr(i) for i in range(128)}|{chr(i) for i in range(0xff61,0xffa0)}):
            for m,x in spells(c,20):
                audit(20,r,c,m,x)
        clear()

    # The first UTF-16 byte is already present. The next completion
    # must be active, which determines the first byte of the new word.
    for a in range(256):
        r = bytes([a])
        for b in range(256):
            if chr(a*256+b) not in active:
                continue
            for c,m,x in first[b]:
                audit(25,r,c,m,x)
            if chr(b) in AN:
                audit(25,r,chr(b),2,bytes([b]))
        clear()

    # Similarly, enumerate every proper UTF-8 prefix of an active
    # completion and all compatible native words.
    for d in sorted(active):
        s = d.encode()
        for k in range(1,len(s)):
            for c,m,x in first[s[k]]:
                if x.startswith(s[k:]):
                    audit(26,s[:k],c,m,x)
        if back.suffix.cache_info().currsize>10000:
            clear()

    extras = 0
    for (e,r),rows in sorted(empty_lead().items()):
        for a,m,p,t in sorted(rows):
            assert (e,m,r,'') in back(a,p,t)
            assert (e,m,p,t) in successors(e,r,'')
            if write:
                write(e,r,p,'',t,m,13 if m in (8,13) else 3)
            extras+=1
    assert counts=={0:32909,20:135084,25:562998,26:458733}
    print('Aligned and shifted checks',sorted(counts.items()))
    print('Total',sum(counts.values()),'plus zero-lead moves',extras)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
