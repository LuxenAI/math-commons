"""Sharp 7-Q to 4-Q minima for every t >= 15. See PERIOD_Q15.md."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from cuts import proofs
from kanji_cut import segments
from larger import tables
from mappings import CODECS, SINGLE
from optimize import capacity, certify
from period import price
from period_35 import crossings, optimum, witness
from period_phase import build, filtered, read, saved
from period_strict import parse, score
from projection import floor

OUT = Path('out/period-q15')


def paths(rebuild):
    file = OUT/'paths.txt'
    prefix = OUT/'prefix.txt'
    if rebuild:
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            exe = build(folder)
            rules = folder/'rules'
            tables(rules)
            with rules.open() as f:
                z = run([exe,'0','647','--tier','39'],stdin=f,capture_output=True,check=True)
            file.write_bytes(z.stdout)
            prefix.write_bytes(z.stderr)
    assert prefix.read_text().splitlines() == ['phase 0 729277 727246 99612','phase 1 685232 685011 9707']
    _, rows, counts = read(file,0,39)
    _, old, _ = read(saved(0,35),0,35)
    assert counts == [365374,15395]
    for r in range(2):
        assert filtered(rows[r],35) == old[r]
    print('Narrow score 647, paths',*map(len,rows),'SHA-256',sha256(file.read_bytes()).hexdigest())
    return rows


def lower(rows):
    assert [capacity(v,'Q') for v in (3,4,6,7)] == [272,384,608,704]
    assert 8*(20+29)>384 and 384+15*12<=608
    assert price(15,0) == 334 and price(16,0) == 342
    for s in rows[1]:
        fields = s.split()
        assert fields[2:4] == ['1','26.4=bd/bdbdef'] and int(fields[1].split('+')[1]) >= 57
    special = set()
    counts = Counter()
    most = -1
    for s in rows[0]:
        row,k,y,a,m,tail = parse(s,0)
        delta = y-price(k,0)
        assert 1 <= k <= 15 and 0 <= delta <= 39
        if tail:
            assert (a == 20 and tail == b'\xbd' and delta >= 19 or
                    a == 16 and tail in (b'\x83',b'\x97') and delta >= 19 or
                    a == 13 and tail == b'\x98' and delta >= 3)
            counts[a] += 1
            continue
        assert row[-1][1] == {(26,4)} and (a == 29 or a == 3 or a in SINGLE)
        assert m == 4 or (m==13 and a==29 and delta>=32)
        assert a!=29 or delta>=11
        counts['aligned'] += 1
        for v in range(2):
            if v and (m==13 or (a==29 and k==15)):
                continue
            r = (0,16,8)[(15-k)%3]
            need = delta+(score(k,0)+r-score(15,0))//3+8*(v and a!=29)
            if need > 39:
                continue
            gain = segments(row,0)-y+24*((15>k)+v)
            most = max(most,gain)
            if 373+gain>608:
                assert gain==236 and a==22 and need==35
                # At least ceil(4j/3) exterior bytes to gain j extra
                # Byte bytes, plus any required high singleton on 22.
                body = 8*((4*(15-k)+2)//3+v)
                assert y+body==369 and 373-y-body<8
                special.add((k,delta,v,y,body))
    assert most == 236
    assert special == {(5,19,1,249,120),(6,27,1,265,104),(6,35,0,273,96)}
    print('Forward',dict(counts),'maximum saving through P+39',most)
    print('Exceptions (k,delta,v,y,body)', sorted(special))
    for t in range(16,21):
        cap = 376 if t==16 else 384
        d = cap-price(t,0)
        if d<0:
            assert t==20
            print('t',t,'minimum',price(t,0),'above capacity')
            break
        assert d <= 34
        upper = cap+optimum(t,0,d)[0]
        assert upper<=608
        print('t',t,'Y through',cap,'strict at most',upper)
    else:
        raise AssertionError('Count bound not reached')


def example(t=15,ending='»'):
    if t==16:
        return witness(16,0,35)
    assert t==15 and ending in ('»','\xa0')
    s,z = witness(3,0,32)
    prefix = '😀'*4
    return prefix+s[:-1]+ending+'В', prefix.encode()+z[:-1]+(ending+'В').encode('cp1251')


def fixtures():
    for t,ending,suffix,bits in ((15,'»','15',374),(15,'\xa0','15b',374),(16,'»','16',377)):
        s,z = example(t,ending)
        for expanded, tag in ((False,'strict'), (True,'expanded')):
            version,plan,png = certify(s,z,'Q',expanded)
            assert (version,plan.bits) == ((4,bits) if expanded else (7,613))
            assert next(proofs(s,z,expanded))['bits'] == plan.bits
            (OUT/f'{suffix}-{tag}.png').write_bytes(png)
        assert floor(s,z,0) == bits
        assert any(a==30 and m==13 and b'\xa1\xa4' in data for a,m,data in plan.segments)
        assert sum(len(data)-len(data.decode(CODECS[a])) for a,m,data in plan.segments if m==4)==t
        print('Both readers Q t',t,'613 to',bits,'payload',z.hex(),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--rebuild',action='store_true')
    OUT.mkdir(exist_ok=True,parents=True)
    crossings()
    lower(paths(cli.parse_args().rebuild))
    fixtures()
