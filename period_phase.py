"""Check the two-sided prefix bound and complete path controls in PERIOD_PHASE.md."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from larger import tables
from mappings import alphabet
from onset import catalog
from period import implicit
from period_early import PREFIX, compile_search
from period_strict import contacts

OUT = Path('out/period-phase')


def starters():
    old = dict(alphabet())
    for direction in (1, -1):
        exact, _, starts = catalog(old, direction)
        assert all(a and not hit and len(y) <= 3 for q, (x, y, a, m, hit) in starts)
        native = {(q,a,m) for q,(_,_,a,m,_) in starts if m != 4}
        assert native == ({(bytes([c]), a, 13) for a in (29, 30)
                           for c in (0xa6, 0xae, 0xb1) if c != 0xa6 or a == 29}
                          if direction == 1 else set())
        for q, a, _ in native:
            assert not any((q+y).startswith(x) for rows in exact.values()
                           for x,y,p,_,hit in rows if hit or (a == p == 30))
        print('Direction', direction, 'starts', len(starts), 'native labels and queues', len(native))
    implicit(old, 731)


def build(folder):
    exe = folder/'phase'
    run(['g++','-std=c++20','-D_GLIBCXX_ASSERTIONS','-O3','-DQR_PERIOD_PHASE',
         '-DQR_PERIOD_BOTH','period.cpp','-o',exe], check=True)
    return exe


def enumerate_paths(exe, rules, b, d, target, early=False):
    cap = (530,608,614)[b] + 3*d
    with rules.open() as f:
        z = run([exe,str(b),str(cap),'--tier',str(d)],stdin=f,capture_output=True,check=True)
    if early:
        assert z.stderr.decode().splitlines() == PREFIX
    else:
        (OUT/f'prefix-{d}-{b}.txt').write_bytes(z.stderr)
    target.write_bytes(z.stdout)


def saved(b,d):
    return OUT/f'paths-{d}-{b}.txt'


def controls(b):
    return contacts(0,629) if not b else OUT/'early-33-1.txt'


def rebuild():
    OUT.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rules = folder/'rules'
        tables(rules)
        regular = compile_search(folder, True, True)
        phase = build(folder)
        for b in (0,1):
            enumerate_paths(regular,rules,b,33,controls(b),True)
            for d in (33,35):
                enumerate_paths(phase,rules,b,d,saved(b,d))


def lines(file):
    return file.read_text().splitlines()


def read(file,b,d):
    """Check the score tags, directions and guard on reconstruction counts."""
    results, paths, calls = [], [[],[]], []
    for line in lines(file):
        if line.startswith('result '):
            r,cap,n,m,*scores = map(int,line.split()[1:])
            assert cap == (530,608,614)[b]+3*d and r == len(results) == len(calls)
            assert len(scores)==3 and n>0 and m>0
            results.append((n,m,scores))
        elif line.startswith('calls '):
            assert len(calls)+1 == len(results)
            calls.append(int(line.split()[1]))
            assert len(paths[r]) < calls[-1] <= 3500000
        else:
            assert line.startswith('path ') and len(calls)+1 == len(results)
            j,p = map(int,line.split()[1].split('+'))
            assert j in range(3) and 0<=p<=3*d and not p%3
            paths[r].append(line)
    assert len(results)==len(calls)==2
    return results, paths, calls


def wide(line):
    """Reprice a middle-width retained interval at the widest counts."""
    fields = line.split()
    j,p = map(int,fields[1].split('+'))
    labels = [x.split('=')[0] for x in fields[3:-1]]
    n = sum(s != prev and not s.endswith('.4') for prev,s in zip(['']+labels,labels))
    assert n and '30.13' in labels
    fields[1] = f'{j}+{p+6*(n-1)}'
    return ' '.join(fields)


def filtered(rows,d):
    return [s for s in rows if int(s.split()[1].split('+')[1]) <= 3*d]


def compare(b):
    original, paths, calls = read(controls(b), b, 33)
    revised, new, after = read(saved(b,33), b, 33)
    assert paths == new and calls == after
    expected = [f'phase 0 {729277+b} 727246 99612', 'phase 1 685232 685011 9707']
    for d in (33,35):
        assert lines(OUT/f'prefix-{d}-{b}.txt') == expected
        print('Band',b,'budget',d,'SHA-256',sha256(saved(b,d).read_bytes()).hexdigest())
    larger, more, full = read(saved(b,35), b, 35)
    for r in range(2):
        assert original[r][2] == revised[r][2] == larger[r][2]
        assert filtered(more[r],33) == paths[r]
        print('Band',b,'direction',r,'33',original[r][:2],revised[r][:2],
              'paths',len(paths[r]),'calls',calls[r],
              '35',larger[r][:2],'paths',len(more[r]),'calls',full[r])
    if b:
        direct = read(Path('out/period-budget/contacts-2.txt'),2,27)[1]
        for r in range(2):
            repriced = list(map(wide,more[r]))
            assert Counter(filtered(repriced,27)) == Counter(direct[r])
            print('Wide direction',r,'through 27',len(direct[r]),'through 35',len(filtered(repriced,35)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--rebuild',action='store_true')
    if cli.parse_args().rebuild:
        rebuild()
    starters()
    for b in range(2):
        compare(b)
