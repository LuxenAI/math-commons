"""Independent pricing of the fixed-byte parallel-sign examples."""
from functools import cache

from free_floor import AN, INF, ROOTS, SET, WIDTH
from mappings import PLAIN, units
from source_eci import single


def no_implicit(text,raw):
    # A Latin-1 or plain ASCII prefix is impossible on these inputs.
    assert ord(text[0])>255 and text[0] not in PLAIN
    assert 20 not in units(text[0])
    # Check the entire no-ECI case even if all heuristic tests succeed.
    for page in ROOTS:
        row = {0}
        for c in text:
            u = units(c)
            data = [u.get(-page),PLAIN.get(c)]
            if len(u.get(20,b''))==2:
                data.append(u[20])
            if c in AN:
                data.append(c.encode())
            row = {i+len(w) for i in row for w in data if w and raw.startswith(w,i)}
            if not row:
                break
        assert len(raw) not in row


def price(text,raw,extended,band):
    """At each JS boundary store only fully read C++ scalars plus leftover bytes."""
    no_implicit(text,raw)
    assert not set(text).intersection('\ufeff\ufffd')
    heads = {m:6*(4+4*(m==13)+width[band]) for m,width in WIDTH.items()}

    @cache
    def consume(e,j,k,end):
        # Raw [j:end] is awaiting conversion on e. Look no further than
        # end. Retain any final proper prefix until the next JS word.
        while j<end:
            if k==len(text):
                return None
            for n in range(1,min(4,end-j)+1):
                c = single(e,raw[j:j+n])
                if c is not None:
                    if c!=text[k]:
                        return None
                    j += n
                    k += 1
                    break
            else:
                if end-j>=4:
                    return None
                break
        return j,k

    # State is JS byte offset, start of unconverted bytes, number of
    # completed C++ scalars, assignment, and JS mode.
    row = {(0,0,0,0,0):0}
    peak = 1
    for c in text:
        u = units(c)
        native = []
        if c in AN:
            native.append((2,c.encode(),33))
        if c in AN[:10]:
            native.append((1,c.encode(),20))
        if c in PLAIN:
            native.append((13,PLAIN[c],78))
        if len(u.get(20,b''))==2:
            native.append((8,u[20],78))
        if extended and c=='∥':
            native.append((8,bytes.fromhex('8161'),78))
        nxt = {}
        for (i,j,k,page,mode),cost in row.items():
            for e in (SET if i==j else (page,)):
                words = native
                if e in u:
                    words = native+[(4,u[e],48*len(u[e]))]
                for m,w,fee in words:
                    if not raw.startswith(w,i):
                        continue
                    end = i+len(w)
                    pos = consume(e,j,k,end)
                    if pos is None:
                        continue
                    value = cost
                    if page!=e or mode!=m:
                        value = 6*((cost+5)//6)+heads[m]+72*(page!=e)
                    key = (end,*pos,e,m)
                    nxt[key] = min(nxt.get(key,6*INF),value+fee)
        row = nxt
        peak = max(peak,len(row))
    return min(((z+5)//6 for (i,j,k,_,_),z in row.items()
                if i==j==len(raw) and k==len(text)),default=None),peak


def check(text,raw):
    from optimize import capacity
    for flag in (False,True):
        costs = []
        for b,v in enumerate((9,26,40)):
            lower,peak = price(text,raw,flag,b)
            print('Extra word',flag,'band',b,'minimum',lower,'peak states',peak,flush=True)
            assert lower is not None
            if b<2:
                assert lower>capacity(v,'L')
            costs.append(lower)
        yield costs[-1]


if __name__=='__main__':
    from pathlib import Path
    import sys
    if not __debug__:
        raise RuntimeError('Enable assertions')
    t,h = Path(sys.argv[1]).read_text(encoding='utf8').split('\n')[:2]
    print(list(check(t,bytes.fromhex(h))))
