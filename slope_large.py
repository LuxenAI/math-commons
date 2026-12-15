"""Retained counts nine through fourteen for the rational slope inequality."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from larger import tables
from period_q_tails import pairs
from short_labels import check


def arithmetic():
    # J + 3h + 6u + (53/23)t < 2560/23 with J>=76.
    assert 23*(76+3)+53*15>=2560
    for t,limit in enumerate((4,4,3,2,1,1),9):
        top = (2560-53*t-1)//23
        assert top<=90 and top-3<88
        assert (top-76)//3==limit and limit+t<=15
        print('Extra',t,'J+3h+6u at most',top,'h+2u through',limit)
    assert 24*23>340


def catalog(table):
    for rev in (False,True):
        shapes = check(table,rev)
        possible = {p for j in range(88) for p in shapes[j]}
        expected = {'FSC'} if rev else {'FSC','GSC','TSC'}
        # SHIFT_EXIT and LAST_GROUP exclude endings on 20. HSC has no
        # multibyte Byte word, so cannot have a positive retained count.
        assert {s for s in possible if not s.endswith(('K','B')) and s!='HSC'}==expected
    dots = set()
    for line in table.read_text().splitlines():
        a,b,p,m,_,hit = line.split()
        x,y = bytes.fromhex(a),bytes.fromhex(b)
        if hit=='1':
            dots.add(x)
        if p=='26':
            assert len(x)<=len(y) and min(y)>=128 and len(y)>=2
        if p=='30':
            assert len(x)<=3 and min(y)>=128
        if m=='4' and p in ('28','29'):
            assert len(y)==2
    assert dots=={bytes.fromhex(s) for s in ('b7','c2b7','a150')}


def compile_checker(folder):
    source = Path('narrow_l.cpp').read_text()
    ring = source[source.index('// A singleton suffix contracts'):
                  source.index('// Ordinary Hanzi and optional GB2312')]
    ring = ring.replace('const Index& index','const Page& index').replace('index.exact','index.full')
    (folder/'slope_ring.inc').write_text(ring)
    exe = folder/'slope'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         '-iquote',folder,'slope_large.cpp','-o',exe],check=True)
    return exe


def validate(result):
    rows = iter(result.splitlines())
    for d in (1,-1):
        prior = [0]*4
        for p in (29,28,26):
            a,b,*counts,hits = map(int,next(rows).split())
            assert (a,b)==(d,p) and hits==0
            assert all(x>=y for x,y in zip(counts,prior,strict=True))
            prior = counts
        assert all(n>0 for n in prior)
        print('Direction',d,'prefix/shared/boundaries/final visits',*prior,'no contact')
    assert not list(rows)


def verify(folder,controls):
    arithmetic()
    table = folder/'rules'
    masks = folder/'pairs'
    tables(table)
    catalog(table)
    pairs(table,masks)
    args = [compile_checker(folder),masks,'9','14']
    with table.open() as f:
        result = check_output([*args,'--controls'],stdin=f,text=True)
    assert result=='Direct completion and both prefix controls passed\n'
    print(result,end='',flush=True)
    if not controls:
        with table.open() as f:
            validate(check_output(args,stdin=f,text=True))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = ArgumentParser()
    cli.add_argument('--controls',action='store_true')
    with TemporaryDirectory() as tmp:
        verify(Path(tmp),cli.parse_args().controls)
