"""Check the peak-three witnesses through equality at the outer count widths."""
import ctypes as ct
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_three import Edges, HEADER, explore, meeting, mode


def verify():
    g = Edges()
    with TemporaryDirectory() as folder:
        so = Path(folder)/'three.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',str(Path(__file__).with_name('core_three.cpp')),
             '-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        for band,total,start,marker,free,target,cut,shift in (
                (0,2283,188,37,1292,2058,438,204),
                (2,2499,200,41,1444,2258,463,217)):
            h = {m:HEADER[m][band] for m in HEADER}
            minimum = total-marker-free
            first = [('±',mode(15,13),25+h[13],1)]
            rows = meeting(g,h,first,[('∥',0,0,0)],minimum,cut,None)
            assert all(d>=minimum for d,n in rows)
            extra = target-(1658,1761,1831)[band]+1
            assert explore(lib,g,band,3,extra,shift)==target
            assert start+marker+target==total
            print('Peak three minimum',total,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
