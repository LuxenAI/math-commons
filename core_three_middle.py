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
    joins = meeting(g,h,start,[('∥',0,0,0)],996,455,None)
    assert all(d>=996 for d,n in joins)
    assert 996+39+1384==2419
    with TemporaryDirectory() as folder:
        so = Path(folder)/'three.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_name('core_three.cpp')),
             '-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        assert explore(lib,g,1,3,426,217)==2186
    assert 194+39+2186==2419
    print('Peak three lower bound at middle widths',2419)
    for level,want in zip('LMQH',(11,13,16,18),strict=True):
        assert capacity(want-1,level)<2419
        print(level,'through version',want-1,'capacity',capacity(want-1,level),
              'excluded, need at least version',want)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
