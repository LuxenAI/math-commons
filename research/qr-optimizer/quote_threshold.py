"""A three-bit move across 146 capacity boundaries. See QUOTE_THRESHOLD.md."""
import csv
from pathlib import Path
from cuts import factors, words
from kanji_cut import segments
from emit import render, stream
from optimize import band_of, capacity, first
from period_43 import slow

OUT = Path('out/quote-threshold')
SHOW = {(3,'M'),(4,'Q'),(9,'L'),(10,'Q'),(26,'M'),(27,'H'),(39,'L')}


def pair(v,level):
    """Fit the fixed 24-byte core to one capacity using a common prefix."""
    text,z = slow()
    text = text[2:].replace('··','·')
    z = z[8:10]+z[12:]
    assert len(z)==24 and z[:6].hex()=='d8b7a1a4a1b1'
    b = band_of(v)
    cap = capacity(v,level)
    digits = '123456' if b==2 else ''
    # 289 narrow, 315 middle, 317 wide. In the wide band,
    # six initial digits add 38 bits and restore residue 3.
    extra = cap+(1,3,3)[b]-(289,315,355)[b]
    if extra<0:
        return
    assert extra%8==0
    k,r = divmod(extra//8,4)
    prefix = '😀'*k+'a'*r
    text = digits+prefix+text
    raw = digits.encode()+prefix.encode()+z
    lead = ((0,1,digits.encode()),) if digits else ()
    lead += ((26,4,prefix.encode()+z[:2]),)
    def plan(cut):
        return lead+((30,13,z[2:cut]),(29,4,z[cut:16]),(22,4,z[16:]))
    return text,raw,plan(4),plan(6)


def core():
    text,z,_,_ = pair(4,'H')
    assert words('😀',True,0)=={'😀'.encode():{(26,4)}}
    costs = []
    for expanded in (False,True):
        chains = list(factors(text,z,expanded))
        assert len(chains)==1+expanded and all(not i for i,_ in chains)
        for _,row in chains:
            x,choices = row[0]
            assert choices=={(26 if len(x)==2 else 24,4)}
        costs.append(tuple(min(segments(row,b) for _,row in chains) for b in range(3)))
    assert costs==[(528,630,634),(286,312,314)]
    return costs


def predicted(text,level,costs,expanded):
    # Prefix words have forced bytes. Every emoji requires assignment 26.
    # A lower-case a can attach to either side. The initial digits need
    # at least min(Byte body, one Numeric header plus Numeric body).
    n = text.count('😀')
    a = text.count('a')
    for v in range(1,41):
        b = band_of(v)
        bits = costs[expanded][b]+32*n+8*a
        if text.startswith('123456'):
            bits += min(48,14+2*b+20)
        if n and not expanded:
            bits += (24,32,32)[b]
        if bits<=capacity(v,level):
            return v,bits
    raise AssertionError('No version fits')


def verify(replay=True):
    costs = core()
    OUT.mkdir(exist_ok=True,parents=True)
    rows = []
    for v in range(1,40):
        b = band_of(v)
        for level in 'LMQH':
            entry = pair(v,level)
            if entry is None:
                assert v<=2 or (v==3 and level in 'QH')
                continue
            s,z,old,new = entry
            cap = capacity(v,level)
            y = len(stream(v,new))
            original = len(stream(v,old))
            assert original==cap+(1 if not b else 3)==y+3
            before = len(stream(v+1,old))
            assert before<=capacity(v+1,level)
            found,plan = first(s,z,level)
            assert (found,plan.bits)==(v,y)==predicted(s,level,costs,True)
            strict = first(s,z,level,False)
            assert strict is not None
            w,x = strict
            assert (w,x.bits)==predicted(s,level,costs,False)
            if replay:
                for tag,u,runs in (('before',v+1,old),('after',v,new),('strict',w,x.segments)):
                    png = render(s,z,level,u,runs)
                    if (v,level) in SHOW:
                        (OUT/f'{v}{level}-{tag}.png').write_bytes(png)
            saved = (21+4*v)**2-(17+4*v)**2
            rows.append((v,level,cap,original,y,before,w,x.bits,len(z),saved))
        print('Through version',v,'boundaries',len(rows),flush=True)
    assert len(rows)==146
    if replay:
        with (OUT/'cases.csv').open('w',newline='') as f:
            out = csv.writer(f)
            out.writerow('target,level,capacity,before_at_target,after,before_at_next,strict_version,strict_bits,bytes,modules_saved'.split(','))
            out.writerows(rows)
        print('Both readers passed',3*len(rows),'symbols including the strict encodings')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
