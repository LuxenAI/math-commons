"""Tighten the middle band to settle all four correction levels."""
import ctypes as ct
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_three import Edges, HEADER, explore, meeting, mode
from optimize import capacity


def verify():
    g = Edges()
    h = {m:HEADER[m][1] for m in HEADER}
    start = [('±',mode(15,13),25+h[13],1)]
    joins = meeting(g,h,start,[('∥',0,0,0)],938,432,None)
    assert all(d>=938 for d,n in joins)
    assert 938+39+1384==2361
    with TemporaryDirectory() as folder:
        so = Path(folder)/'three.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_name('core_three.cpp')),
             '-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        assert explore(lib,g,1,3,367,197)>=2128
    assert 194+39+2128==2361
    print('Peak three lower bound at middle widths',2361)
    for level,want in zip('LMQH',(11,13,16,18),strict=True):
        assert capacity(want-1,level)<2361
        print(level,'through version',want-1,'capacity',capacity(want-1,level),
              'excluded, need at least version',want)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
