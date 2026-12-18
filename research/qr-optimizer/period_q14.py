"""Exact narrow savings through P+42 and sharp 7-Q to 4-Q prices at t=13,14. See PERIOD_Q14.md."""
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
from period_35 import crossings, optimum as earlier, witness as previous
from period_phase import build, filtered, read
from period_q15 import OUT as EARLIER
from period_strict import parse, score
from projection import floor

OUT = Path('out/period-q14')


def example(t=14):
    if t==13:
        return ('😀😀ط··‘Є‘Р„‘РяР’ВВ\xa0',
                bytes.fromhex('f09f9880f09f9880d8b7c2b7a1a4e28098d084e28098d08491d0ffd092c2c2a0'))
    assert t==14
    text = '😀😀☃ط·‘Є‘Р„‘РяР’ВВ\xa0\xa0'
    payload = bytes.fromhex('f09f9880f09f9880e29883d8b7a1a4e28098d084e28098d08491d0ffd092c2c2a0a0')
    return text,payload


def fixture(t,x,y):
    OUT.mkdir(exist_ok=True,parents=True)
    s,z = example(t)
    for expanded,tag in ((False,'strict'),(True,'expanded')):
        version,plan,png = certify(s,z,'Q',expanded)
        assert (version,plan.bits)==((4,y) if expanded else (7,x))
        assert next(proofs(s,z,expanded))['bits']==plan.bits
        (OUT/f'{t}-{tag}.png').write_bytes(png)
    assert floor(s,z,0)==y
    assert any(a==30 and m==13 and b'\xa1\xa4' in data for a,m,data in plan.segments)
    assert sum(len(data)-len(data.decode(CODECS[a])) for a,m,data in plan.segments if m==4)==t
    print('Both readers Q t',t,x,'to',y,'payload',z.hex(),flush=True)


def forward(paths):
    assert [capacity(v,'Q') for v in (3,4,6,7)] == [272,384,608,704]
    assert 8*(20+29)>384 and 384+15*12<=608
    assert price(14,0)==326
    # Two disjoint marked intervals would exceed the score budget,
    # even allowing them to share their entire boundary opening.
    assert 2*514-3*28 > 530+3*42
    counts = Counter()
    high = {}
    for s in filtered(paths,42):
        big = s.split()[3].startswith('28.')
        row,k,y,a,m,tail = parse(s,0,big5=big)
        delta = y-price(k,0)
        assert 1<=k<=14 and 0<=delta<=42
        if tail:
            assert not big and m==4
            assert (a==20 and tail==b'\xbd' and delta>=19 or
                    a==16 and tail in (b'\x83',b'\x97') and delta>=19 or
                    a==13 and tail==b'\x98' and delta>=3)
            counts[a] += 1
            continue
        assert row[-1][1]=={(26,4)}
        assert a==29 or a==3 or a in SINGLE
        assert m==4 or (m==13 and a==29 and delta>=32)
        assert a!=29 or delta>=11
        if big:
            assert delta==40
        counts['Big5' if big else 'UTF-8'] += 1
        key = k,delta,a==29,m,big
        high[key] = max(high.get(key,-9999),segments(row,0)-y)
    print('Forward through P+42',dict(counts),'classes',len(high),flush=True)
    assert counts=={"Big5":4,"UTF-8":12472,13:5294,20:125,16:460}
    for t in range(1,18):
        table = [-1]*43
        for (k,delta,gb,m,big),gain in high.items():
            if k>t:
                continue
            r = (0,16,8)[(t-k)%3]
            adjust = score(k,0)+r-score(t,0)
            assert adjust in (0,24)
            for v in range(2):
                if v and m==13:
                    continue
                need = delta+adjust//3+8*(v and not gb)
                if v and gb and k==t:
                    need += 29
                saving = gain+24*((t>k or big)+v)
                for d in range(need,43):
                    table[d] = max(table[d],saving)
        for d in range(35,43):
            assert table[d]==optimum(t,d)[0], (t,d,table[d])
        print('t',t,'savings at +35 to +42',*table[35:])
    assert 352+optimum(13,42)[0]==588 and 368+optimum(14,42)[0]==607


def optimum(t,d):
    if t<1 or not 0<=d<=42:
        raise ValueError
    if d<40 or (t>=7 and t%3==1):
        return earlier(t,0,min(d,35))
    return ((0,170,194,215,215)[t] if t<5 else 239),40


def witness(t,d):
    _,delta = optimum(t,d)
    if delta<=35:
        return previous(t,0,delta)
    if t in (1,2):
        p = '߿' if t==2 else ''
        return p+'ط·”Ī§Ļ§ĶвТТ\xa0Т',p.encode()+bytes.fromhex('d8b7a1a4a1b1cfa7a6a7d3d2c2c2a0c2')
    q,r = divmod(t-3,3)
    p = '😀'*q+('', '߿', '☃')[r]
    text = p+'ط··‘Є‘РяР’ВВ\xa0'
    z = p.encode()+bytes.fromhex('d8b7c2b7a1a4a1aed08491d0ffd092c2c2a0')
    return (text,z) if t==4 else (text+'В',z+b'\xc2')


def controls():
    for t in range(1,18):
        g,d = optimum(t,42)
        s,z = witness(t,42)
        y = price(t,0)+d
        for expanded in (False,True):
            v,plan,png = certify(s,z,'Q',expanded)
            assert v<=9 and plan.bits==next(proofs(s,z,expanded))['bits']==(y if expanded else y+g)
            if t in (1,14):
                tag = 'expanded' if expanded else 'strict'
                (OUT/f'gain-{t}-{tag}.png').write_bytes(png)
        assert floor(s,z,0)==y
        assert any(a==30 and m==13 and b'\xa1\xa4' in data for a,m,data in plan.segments)
        assert sum(len(data)-len(data.decode(CODECS[a])) for a,m,data in plan.segments if m==4)==t
        print('Equality both readers Q t',t,'d',d,y+g,'to',y,flush=True)


def check(rebuild):
    OUT.mkdir(exist_ok=True,parents=True)
    file = OUT/'paths.txt'
    prefix = OUT/'prefix.txt'
    if rebuild:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rules = folder/'rules'
            tables(rules)
            with rules.open() as f:
                z = run([build(folder),'0','659','--tier','43'],stdin=f,
                        capture_output=True,check=True)
            file.write_bytes(z.stdout)
            prefix.write_bytes(z.stderr)
    assert prefix.read_text().splitlines()==['phase 0 729277 727246 99612','phase 1 685232 685011 9707']
    results,paths,calls = read(file,0,43)
    assert results==[(47256865,407149,[531,514,530]),(18643518,84362,[579,595,611])]
    assert calls==[725575,24078] and list(map(len,paths))==[58631,608]
    _,before,_ = read(EARLIER/'paths.txt',0,39)
    for i in range(2):
        assert filtered(paths[i],39)==before[i]
    print('Score 659, paths',*map(len,paths),'SHA-256',sha256(file.read_bytes()).hexdigest())
    reverse = filtered(paths[1],42)
    assert len(reverse)==132
    for line in reverse:
        fields = line.split()
        assert fields[2:4]==['1','26.4=bd/bdbdef'] and int(fields[1].split('+')[1])>=57
    print('Reverse through P+42',len(reverse),'all excluded by UTF-8 deficit')
    crossings()
    forward(paths[0])
    fixture(13,613,353)
    fixture(14,629,369)
    controls()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--rebuild',action='store_true')
    check(cli.parse_args().rebuild)
