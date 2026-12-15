"""Independent reverse traversal for the 881- and 977-bit bounds."""
from pathlib import Path
from subprocess import run

from direct_price import prefix_rules
from larger import TMP
from mappings import units
from optimize import HEADER, capacity
from prefix_join import front
from shift_exit import ENTRIES
from shift_prefix import WEIGHTS, prices


def write(path,bound,band):
    reached=front(bound,band)
    table=prefix_rules(True)
    prices(table)
    assert all(q.endswith(b'\xa1\xa4') and 164 not in q[:-2] for q in ENTRIES)
    targets=sorted({x+q[:-2] for q in ENTRIES for x in units('·').values()})
    assert len(targets)==15
    with path.open('w') as f:
        print(bound, *(HEADER[m][band] for m in (4,8,13)),file=f)
        print(*WEIGHTS,file=f)
        print(len(targets),*map(bytes.hex,targets),file=f)
        print(sum(map(len,reached.values())),file=f)
        for q,labels in sorted(reached.items()):
            for (e,m),v in sorted(labels.items()):
                print(q.hex(),e,m,v,file=f)
        for x,e,m,y in sorted(r for rows in table[0].values() for r in rows):
            print(x.hex(),e,m,y.hex(),file=f)


def report(band,log):
    ceiling=(293,354)[band]
    lines=log.splitlines()
    assert len(lines)==15
    for line in lines:
        assert line.startswith(f'Excluded {ceiling} calls ')
    total=ceiling+1+12+HEADER[13][band]+13+(546,579)[band]
    print(log,end='')
    print('Band',band,'minimum at least',total,flush=True)
    assert total==(881,977)[band]
    if band==0:
        assert capacity(9,'H')<total
    else:
        assert capacity(10,'H')<total<=1107<=capacity(11,'H')<1145<=capacity(12,'H')


def verify():
    TMP.mkdir(exist_ok=True)
    program=TMP/'shift-depth'
    run(['g++','-O3','-std=c++20','-D_GLIBCXX_ASSERTIONS','-Wall','-Wextra',
         'shift_depth.cpp','-o',program],check=True)
    for band,bound,limit in [(0,131,293),(1,141,354)]:
        path=TMP/f'depth-{band}.txt'
        write(path,bound,band)
        with path.open('r') as data:
            result=run([program,str(limit)],check=True,text=True,stdin=data,capture_output=True)
        report(band,result.stdout)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
