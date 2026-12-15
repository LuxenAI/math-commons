"""Sharp expanded prices by extra Byte count for 7-Q to 4-Q. PERIOD_Q.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs
from larger import TMP, tables
from mappings import CODECS, HANZI, SINGLE, alphabet, units
from onset import catalog
from optimize import capacity, certify
from period import price
from period_h import extras
from period_q_tails import forward, pairs, reverse
from projection import floor

OUT = Path(__file__).with_name('out')/'period-q'
Y = (308,278,278,286,294,302,305,305,321,326,329)
X = (624,616,616,624,632,616,616,616,632,616,613)


def example(t):
    if t == 0:
        text, h = '\u3000‘źĽĽĄĄˇ·”Ī§Ļ§ĶввТТ\xa0', 'a1a1a1aebca5a5a1a1b7a1a4a1b1cfa7a6a7d3d2d2c2c2a0'
    elif t == 1:
        text, h = 'ط·”Ī”ĪĄЮАоАюАўР’ВВ»№', 'd8b7a1a4a1b1cea1cec0dec0eec0fec0a2d092c2c2bbb9'
    elif t == 2:
        text, h = '߿ط·”Ī§Ю§о§ю§ўББССџ\xa0', 'dfbfd8b7a1a4a1b1cea7dea7eea7fea7a2c1c1d1d19fa0'
    elif t in (3,4):
        p = '߿' if t == 3 else '☃'
        text, h = p+'ط··”Ī§Ю§о§ю§ўББСџ\xa0', p.encode().hex()+'d8b7c2b7a1a4a1b1cea7dea7eea7fea7a2c1c1d19fa0'
    elif t == 5:
        text, h = '😀߿ط·”Ī§Ю§о§ю§ўБССџ\xa0', 'f09f9880dfbfd8b7a1a4a1b1cea7dea7eea7fea7a2c1d1d19fa0'
    elif t in (6,8):
        p = '߿' if t == 6 else '😀'
        text = p+'ط·ˇぁ忖ЁввЇбТаВвТТ\xa0\xa0'
        h = p.encode().hex()+'d8b7a1a4a1a6a4a1e2e2a7a7d2d2a7d1c2d0b2d2c2c2a0a0'
    elif t == 7:
        text, h = 'ط·ˇぁ忖♀вЁввЇбТаВвТ\xa0', 'd8b7a1a4a1a6a4a1e2e2a1e2a7d3a7a7d2d2a7d1c2d0b2d2c2a0'
    elif t == 9:
        text, h = '😀ط·”¤””и”§и§ц§іСџ\xa0', 'f09f9880d8b7a1a4a1b1a1e8a1b1a1b1a7daa1b1a7e8a7f6a7b3d19fa0'
    else:
        assert t == 10
        text, h = '😀ط··‘Є‘Р„‘РяР’ВВ\xa0\xa0', 'f09f9880d8b7c2b7a1a4e28098d084e28098d08491d0ffd092c2c2a0a0'
    return text, bytes.fromhex(h)


def fixtures():
    OUT.mkdir(exist_ok=True, parents=True)
    for t in range(len(Y)):
        text, raw = example(t)
        for expanded, version, bits in ((False,7,X[t]), (True,4,Y[t])):
            v, plan, png = certify(text, raw, 'Q', expanded)
            assert (v,plan.bits) == (version,bits), (t,v,plan)
            if expanded:
                assert any(a == 30 and m == 13 and b'\xa1\xa4' in z for a,m,z in plan.segments)
                assert sum(len(z)-len(z.decode(CODECS[a])) for a,m,z in plan.segments if m == 4) == t
                assert floor(text, raw, 0) == bits
            else:
                assert next(proofs(text, raw, False))['bits'] == bits
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{t}-{tag}.png').write_bytes(png)
        print('t',t,'strict',X[t],'expanded',Y[t],'excess',Y[t]-price(t,0) if t else '-',
              'both readers',raw.hex(),flush=True)


def contacts(root, count, cap, budget):
    exe = root/'check'
    flags = ['-DQR_H7='+str(count)]
    args = [exe,str(cap),str(budget),root/'index']
    if count:
        flags.append('-DQR_Q7')
        args += [root/'direct',root/'pairs']
    run(['g++','-std=c++20','-O3',*flags,Path(__file__).with_name('sweep.cpp'),'-o',exe],check=True)
    with (root/'table').open() as source:
        result = check_output(args,stdin=source,text=True)
    return parse(result)


def parse(result):
    rows = []
    for line in result.splitlines():
        if line.startswith('states '):
            print(line,flush=True)
        else:
            assert line.startswith('end ')
            rows.append(tuple(map(int,line.split()[1:])))
    return rows


def singletons(rows):
    isolated = [(1,p,3*p-596,13,4,1,1,0,1) for p in range(255,304,8)]
    rest = [(1,p,3*p-612,13,4,1,1,0,0) for p in (293,301)]
    assert sorted(rows) == sorted(isolated+rest)
    for _,p,g,*_ in isolated:
        assert 4*307-616-(3*p-g) == 16 < 4*12
        # A preceding Hanzi cell consumes another twelve score units.
        if p+13 <= 307:
            assert p+g+40+32*((307-p-13)//8) <= 608
    for _,p,g,*_ in rest:
        assert 307-p < 16 and p+g+40*int(p+8<=307) <= 608
    print('t 0, seven isolated and two other starts excluded',flush=True)


def positive(rows, low, high):
    cover = extras(Y[high]-1-182)
    special, rewrite = [], []
    maxima = {t:0 for t in range(low,high+1)}
    for direction,r,g,first,last,end,start,k,tag in rows:
        p = r+8*k
        assert direction == start == end == 1 and first == last == 4 and p >= 182
        for i in range(Y[high]-p):
            for (j,other),v in cover[i].items():
                t = j+k
                if not low <= t <= high or p+i >= Y[t]:
                    continue
                u = p+g
                if u+v > 608:
                    assert not other and Y[t]-p-i <= 8
                    if tag >= 32:
                        rewrite.append((t,p,k,g,i))
                        continue
                    # At most two exterior assignments. A multi-byte
                    # prefix is compulsory for every extra byte.
                    assert tag in (3,*SINGLE) and i%8 == 0
                    n = i//8-j
                    assert n >= (j+2)//3
                    openings = int(j>0)+int(n>(j+2)//3)
                    v = i+24*openings
                    special.append((t,p,k,g,i,j,openings,u+v))
                assert u+v <= 608, (t,p,k,g,i,j,v,tag)
                maxima[t] = max(maxima[t],u+v)
    print('t',low,'to',high,'interior rewrites',len(rewrite),'exterior copies',len(special),flush=True)
    print('Strict upper costs on surviving rows',maxima,flush=True)


def verify():
    assert [capacity(v,'Q') for v in (3,4,6,7)] == [272,384,608,704]
    assert 8*(20+29) > 384 and 384+12*15 < 608
    old = dict(alphabet())
    _, _, starts = catalog(old,1)
    pages = {a for q,(x,y,a,m,hit) in starts if m == 4}
    assert pages == {26,28,29}
    assert all(len(y)>1 for c in old if not c.isascii()
               for a,y in units(c).items() if a in pages)
    assert all(HANZI.get(c) == y for c in old if (y:=units(c).get(29)) and len(y)==2
               and (0xa1 <= y[0] <= 0xa4 or 0xb0 <= y[0] <= 0xfa))
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='audit_q_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        singletons(contacts(root,0,307,612))
        write_index(root/'index',normalize=True)
        reverse()
        forward(root/'table',root/'direct')
        pairs(root/'table',root/'pairs')
        for low, high in ((3,5),(6,8),(9,10)):
            cap = max(Y[t]-1-8*t for t in range(low,high+1))
            score = 4*cap-616+8*high
            print('Normalized cap',cap,'score',score,'t through',high,flush=True)
            positive(contacts(root,high,cap,score),low,high)
    fixtures()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
