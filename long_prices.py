"""Long-input bounds for the two physical header changes.

X is the base price at 27–40 widths. Y is expanded at either 1–9 or
10–26 widths. Read LONG_PRICES.md. Run after implicit_global.py --mixed,
implicit_global.py --wide, and staircase.py.
"""
from subprocess import run,check_output
from bound352 import write_index
from larger import tables,TMP
from staircase import declared
from cases import cycle
from optimize import solve


def compile_sweep(kind):
    binary=TMP/('sweep-'+kind)
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-DQR_'+kind.upper(),
         'sweep.cpp','-o',str(binary)],check=True)
    return binary


def search(kind,cap,limit):
    binary=compile_sweep(kind)
    with (TMP/'transitions.txt').open() as rows:
        output=check_output([str(binary),str(cap),str(limit),str(TMP/'tails.txt')],
                            stdin=rows,text=True)
    result=set()
    for line in output.splitlines():
        if line.startswith('states'):
            print(kind,cap,line,flush=True)
        else:
            assert line.startswith('end ')
            direction,p,g,first,last,end,start=map(int,line.split()[1:])
            assert direction==start==end==1 and first==last==4
            result.add((p,4*p-g))
    return result


def verify(terms,offset):
    """Prove both maxima from the seam on, plus a uniform affine floor."""
    anchor=32*8+offset
    score=5*offset+16
    assert len(terms)==16 and {f for p,f in terms}=={score,score+17,score+32}
    for p,f in terms:
        if p%8==anchor%8:
            continue
        # Below the seam the only other residue has 17 extra score.
        # Of 34 available, 17 remain, insufficient for another
        # declaration, a multibyte character, or a pair of suffix
        # singletons after copying on one common page.
        assert f==score+17 and p+8<anchor
        assert 5*(p+8)-f<1264 and 4*(p+8)-f<1264-anchor
    for t in range(anchor,anchor+8):
        assert max(5*t-1264,4*t-(1264-anchor))<=score+35
        assert 2*t<1264 and t<1264-anchor
    print('Seam',anchor,'minimum 5Y-X',score,'thresholds extend by 8 and 40')


def cycle_induction():
    # All base units forced by the four-state tail proof are Byte.
    # Use the same declaration DP with wide prices to verify the offset.
    t,r=cycle(32)
    assert declared(t[:10],r[:12],0,wide=True)=={(10,12,4):368}
    assert declared('ˇŠˇĐ',bytes.fromhex('b7d0b7a9b7d0'),12,wide=True)=={(4,12,4):160}
    for n in range(32,36):
        case=cycle(n)
        text,raw=case
        dp=declared(text[10:],raw[10:],12,wide=True)
        assert 368+min(v for k,v in dp.items() if k[0]==len(raw)-10)==40*n-16
        assert solve(*case,2,False).bits==40*n-16
        assert solve(*case,1,True).bits==8*n+139
        assert solve(*case,0,True).bits==8*n+113


def edge349(terms):
    """The 12-H cell also needs a price between the early steps."""
    assert len(terms)==12
    for p,f in terms:
        assert f>=598 and p<=349
        # 5*349-1121=624. Spare score <=26. Only non-ASCII
        # singletons may continue the interval, at most one.
        for extra in (0,8):
            if p+extra<=349:
                assert 5*(p+extra)-f<=1112
    print('A wide base price above 1120 requires at least 350 narrow bits')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cycle_induction()
    TMP.mkdir(exist_ok=True)
    tables(TMP/'transitions.txt')
    write_index(TMP/'tails.txt')
    verify(search('mixed','fold',615),113)
    edge349(search('mixed',349,624))
    verify(search('middle','fold',745),139)
