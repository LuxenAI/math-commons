"""Price strict native shifts with distinct Kanji and Hanzi split costs."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from hanzi_bound import fraction
from native_limit import table
from native_unbounded import rules
from optimize import capacity

LEFT, RIGHT = 5780, 6072
BOUND = LEFT+RIGHT


def local():
    f,_ = rules(table())
    for (p,c),rows in f.items():
        for r,t,e,m in rows:
            assert len(t)<=2
            yield p,c,r,*((t+(0,0))[:2]),e,m


def grid():
    pairs = prior = current = 0
    for level in 'LMQH':
        candidates = []
        for u in range(1,40):
            b = 31 if u>=27 else 29
            y = capacity(u,level)
            if u<10:
                y += 3*(y//25)
            for v in range(u+1,41):
                pairs += 1
                x = capacity(v-1,level)+1
                a = 43 if v-1>=27 else 41
                assert 7*a*12 >= (a-b)*258
                assert 7*a*14 >= (a-b)*301
                assert 7*a*18 >= (a-b)*387
                floor = (a-b)*(BOUND+14)
                d = 7*(a*y-b*x)
                prior += d>=(a-b)*(9600+14)
                if d>=floor:
                    current += 1
                    candidates.append((fraction(v,u),v,u))
                elif (level,v,u) in (('L',33,27),('Q',28,23),('H',29,24)):
                    need = (floor+7*b*x+7*a-1)//(7*a)
                    print('Excluded',level,v,'to',u,'aligned minimum',x,
                          'shifted minimum',need,'capacity',y)
        area,v,u = min(candidates)
        drops = [(v,u) for _,v,u in candidates if v-u>=6]
        assert all(v-u==6 for v,u in drops)
        print(level,'area ceiling',1-area,'at',v,'to',u,'six-version pairs',drops)
    assert pairs==3120
    print('Pairs tested',pairs,'earlier survivors',prior,'now',current)


def check():
    data = ''.join(' '.join(map(str,row))+'\n' for row in local())
    assert data.count('\n')==167358
    src = Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'costcuts'
        run(['g++','-std=c++17','-O3',src,'-o',exe],check=True)
        info = check_output([exe,str(LEFT),str(RIGHT)],text=True,input=data)
    assert info.endswith(f'total {BOUND}\n')
    print(info,end='')
    grid()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
