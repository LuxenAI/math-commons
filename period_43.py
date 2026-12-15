"""A one-word resegmentation across the 5-H boundary. See PERIOD_43.md."""
from pathlib import Path

from cuts import factors, proofs
from kanji_cut import segments
from emit import render, stream
from mappings import CODECS, SHARED
from optimize import capacity, certify
from period import price
from projection import floor

OUT = Path('out/period-43')


def count(plan):
    return sum(len(data)-len(data.decode(CODECS[a])) for a,m,data in plan if m==4)


def slow():
    s = '😀😀ط··”¤””и”§и§ц§іСџ'
    z = bytes.fromhex('f09f9880f09f9880d8b7c2b7a1a4a1b1a1e8a1b1a1b1a7daa1b1a7e8a7f6a7b3d19f')
    return s,z


def optimal():
    s = '😀😀😀ط·ˇぁ忖ЁввЇбТаВвТ\xa0'
    z = bytes.fromhex('f09f9880'*3+'d8b7a1a4a1a6a4a1e2e2a7a7d2d2a7d1c2d0b2d2c2a0')
    return s,z


def independent(s,z,expanded,bits):
    rows = list(factors(s,z,expanded))
    assert len(rows)==1+expanded and all(not implicit for implicit,_ in rows)
    assert min(segments(row) for _,row in rows)==bits
    expected = {366:358,369:364}.get(bits,bits)
    assert next(proofs(s,z,expanded))['bits']==expected
    print('Disjoint cut floor',expected,'whole-segment minimum',bits,flush=True)


def examples():
    OUT.mkdir(exist_ok=True,parents=True)
    s,z = slow()
    assert len(z)==34 and SHARED['”']==bytes.fromhex('a1b1')
    runs = ((26,4,z[:12]),(30,13,z[12:14]),(29,4,z[14:26]),(22,4,z[26:]))
    moved = ((26,4,z[:12]),(30,13,z[12:16]),(29,4,z[16:26]),(22,4,z[26:]))
    assert capacity(5,'H')==368 and capacity(6,'H')>=369
    assert count(runs)==14 and count(moved)==13
    assert len(stream(6,runs))==price(14,0)+43==369
    assert len(stream(5,moved))==366 and 656-369==287
    (OUT/'6H.png').write_bytes(render(s,z,'H',6,runs))
    print('Same input before moving A1 B1, both readers 6-H 369 bits',z.hex(),flush=True)
    for expanded,bits,v in ((False,656,8),(True,366,5)):
        version,plan,png = certify(s,z,'H',expanded)
        assert (version,plan.bits)==(v,bits)
        independent(s,z,expanded,bits)
        if expanded:
            assert plan.segments==moved
        (OUT/f'{v}H.png').write_bytes(png)
        print('Both readers',v,'H',bits,'bits',flush=True)
    assert floor(s,z,0)==366
    print('Projection 366. Same bytes and H, 41 squared to 37 squared, saved',41**2-37**2,flush=True)
    s,z = optimal()
    for expanded,bits,v in ((False,632,7),(True,369,4)):
        version,plan,png = certify(s,z,'Q',expanded)
        assert (version,plan.bits)==(v,bits)
        independent(s,z,expanded,bits)
        (OUT/f'{v}Q.png').write_bytes(png)
    assert floor(s,z,0)==369 and count(plan.segments)==14
    assert any(a==30 and m==13 and b'\xa1\xa4' in w for a,m,w in plan.segments)
    print('Both readers at Q. 632 to 369, gain 263',z.hex(),flush=True)


def saving():
    from collections import Counter
    from period_phase import read
    from period_q14 import OUT as prior
    from period_35 import crossings
    from period_strict import parse,score
    from mappings import SINGLE, alphabet, units

    crossings()
    starts = Counter()
    for c,spellings in alphabet():
        for a,y in units(c).items():
            if len(y)==2 and y[0] in (0x83,0x97,0xbd):
                assert y[1:] not in spellings and a!=26
                starts[a] += 1
    assert starts
    print('Two-byte words starting 83, 97 or BD by page',dict(starts),'no singleton closures')
    _,paths,_ = read(prior/'paths.txt',0,43)
    assert [len(x) for x in paths]==[58631,608]
    # An exterior assignment can fit after a crossing at delta=19
    # only at the minimum possible body charge for its residue.
    assert max(score(k,0) for k in (1,2,3))==530 and score(3,0)==522
    counts = Counter()
    peaks = {}
    for s in paths[1]:
        _,tag,before,*labels,after = s.split()
        j,p = map(int,tag.split('+'))
        if before=='1':
            assert labels[0]=='26.4=bd/bdbdef' and p>=57
            if p==57:
                assert j==0
            counts['reverse deficit'] += 1
            continue
        assert before==after=='0' and p==129
        # The retained strict words cost at most one Byte run each.
        # Leave room for an additional opening at either end.
        data = [(x.split('=')[0],x.split('=')[1].split('/')) for x in labels]
        assert all(label.endswith('.4') or label=='30.13' for label,_ in data)
        assert all(0<int(label.split('.')[0])<=30 for label,_ in data)
        jbits = sum(28 if a=='30.13' else 24 for (a,_),b in zip(data,['']+[x[0] for x in data]) if a!=b)
        y = jbits+sum(13 if a=='30.13' else 4*len(v) for a,(u,v) in data)
        x = sum(24+4*len(u) for a,(u,v) in data)
        k = sum(len(v)//2-1 for a,(u,v) in data if a!='30.13')
        assert k%3==j and 3*(y-price(k,0))==p
        assert ''.join(u for a,(u,v) in data)==''.join(v for a,(u,v) in data)
        assert x-y+48<=263
        counts['reverse aligned'] += 1

    exceptions = []
    for s in paths[0]:
        isbig = s.split()[3].startswith('28.')
        row,k,y,a,m,tail = parse(s,0,big5=isbig)
        delta = y-price(k,0)
        assert k>=1 and 0<=delta<=43
        if tail:
            assert m==4
            assert (a==20 and tail==b'\xbd' and delta>=19 or
                    a==16 and tail in (b'\x83',b'\x97') and delta>=19 or
                    a==13 and tail==b'\x98' and delta>=3)
            counts[a] += 1
            continue
        assert row[-1][1]=={(26,4)} and (a in SINGLE or a in (3,29))
        assert m==4 or (m==13 and a==29 and delta>=32)
        # Always allow a full opening at entry. For a singleton
        # assignment, restoring it needs at least eight exterior bits.
        v = m==4 and (a==29 or delta+8<=43)
        saving = segments(row)-y+24*(1+v)
        if saving>263:
            assert (saving,k,delta,a)==(287,8,43,22)
            assert '30.13=c2b7/a1a4 29.4=a1/a1b1 29.4=a4/a1e8' in s
            exceptions.append(s)
        else:
            key = 'new' if delta==43 else 'earlier'
            peaks[key] = max(peaks.get(key,-1000),saving)
        counts['aligned'] += 1
    print('Interval counts',dict(counts),'peaks',peaks,'exceptions',len(exceptions))
    assert counts=={'reverse aligned':192,'reverse deficit':416,'aligned':35905,
                    13:20645,20:461,16:1620}
    assert len(exceptions)==1 and peaks=={'new':263,'earlier':260}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    examples()
    saving()
