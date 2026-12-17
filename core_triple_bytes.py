"""Minimum raw bytes and length at equality for the isolated peak-three event."""
import ctypes as ct
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from core_bits import Edges
from core_bytes import audit
from core_triple_length import search

ROOT = Path(__file__).resolve().parent


def verify():
    g = Edges()
    audit(g.graph)
    # Canonical UTF-8 supplies a copy of every clean BMP character.
    # For packed ASCII there is always a one-byte copy too.
    sizes = [1+(i>=128)+(i>=2048) for i in range(65536)]
    for c,options in g.copies.items():
        sizes[ord(c)] = min(sizes[ord(c)],min(len(w) for _,_,_,w in options))
    with TemporaryDirectory() as folder:
        so = Path(folder)/'bytes.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',
             str(ROOT/'core_triple_bytes.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        lib.lengths.argtypes = [ct.POINTER(ct.c_uint8)]
        lib.lengths.restype = None
        lib.lengths((ct.c_uint8*65536)(*sizes))
        solver = SimpleNamespace(length=lib.byte_distance)
        first = search(solver,g,39,34,22,True,bytes_only=True)
        assert first[0]>=72
        print('No approach reaching three in 71 bytes')
        bridge,n = search(solver,g,66,63,25,False,bytes_only=True)
        print('Minimum bridge bytes',bridge,'maximum steps at equality',n)
        assert (bridge,n)==(127,66)
        assert 2+72+2+76>151 and 2+14+2+bridge+6==151
        assert 1+7+1+n+3==78
        print('Minimum 151 bytes, equality requires 78 scalars')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
