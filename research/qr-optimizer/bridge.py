"""Two base widths constrain one expanded price. Read BRIDGE.md and PRESSURE.md."""
from subprocess import check_output

from bound352 import write_index
from cases import cycle
from larger import tables, TMP
from long_prices import compile_sweep
from optimize import capacity, solve


def certificate():
    TMP.mkdir(exist_ok=True)
    tables(TMP/'transitions.txt')
    write_index(TMP/'tails.txt')
    for name, limit in [('bridge',2493), ('pressure',5641)]:
        run_score(name, limit)


def run_score(name, limit):
    exe = compile_sweep(name)
    with (TMP/'transitions.txt').open() as stream:
        rows = check_output([str(exe), 'fold', str(limit), str(TMP/'tails.txt')],
                            stdin=stream, text=True).splitlines()
    assert len(rows)==2
    for d, row in zip((1,-1),rows):
        tag, direction, visits, hits = row.split()
        assert tag=='states' and int(direction)==d and int(visits)>0 and int(hits)==0
        print(name, row, flush=True)


def lower(level):
    x = capacity(9,level)+1
    z = capacity(10,level)
    # The Byte-only cover of the selected middle-width plan costs a multiple of 8.
    g = 8*((x+7)//8)
    # Copyable, incompatible implicit, incompatible declared respectively.
    declared = max((5*g+8*x-6*z+2494+21)//22, (11*g+24*x-18*z+5642+49)//50)
    prices = ((5*x+7)//8, (x+704+3)//4, declared)
    return min(prices)


def witnesses():
    for n in [*range(32,36),58,563]:
        case=cycle(n)
        x=solve(*case,0,False).bits
        z=solve(*case,1,False).bits
        y=solve(*case,0,True).bits
        assert (x,z,y)==(32*n-8,40*n-16,8*n+113)
        assert 22*y-13*x+6*z == 2494
        assert 50*y-35*x+18*z == 5642
    assert [lower(level) for level in 'LMQH']==[626,513,411,324]
    assert lower("M")==capacity(4,"M")+1
    for level in 'LMQH':
        print('Base version 10',level,'requires at least',lower(level),'bits by this test.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    certificate()
    witnesses()
