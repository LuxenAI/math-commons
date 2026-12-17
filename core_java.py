"""Check the Java prefix obstruction for all pairs covered by core_family.py."""
from base64 import b64encode,b64decode
from itertools import product
from subprocess import check_output

from core_encode import table
from emit import stream
from reader_prior import TMP, packages


def prefixes():
    rows = [table()[str(i)] for i in range(9)]
    assert all(len(row)==1 for row in rows[:-1])
    assert ''.join(row[0][0] for row in rows)=='”±÷≤●∵◆↑∥'
    assert [row[0][1] for row in rows]==[15,30,30,30,30,30,28,28,20]
    assert {x[2] for x in rows[-1]}=={4,8}
    for version in (8,10,27):
        for mask,mark in product(range(32),rows[-1]):
            segments = []
            for i,row in enumerate(rows[:-1]):
                _,e,m,w = row[0]
                assert m==13
                if i in (0,1,6) or mask & (1<<(2,3,4,5,7).index(i)):
                    segments.append((e,m,w))
                else:
                    assert segments[-1][:2]==(e,m)
                    segments[-1] = e,m,segments[-1][2]+w
            bits = stream(version,segments+[mark[1:]])
            bits.put(0,4)
            yield str(version)+' '+b64encode(bytes(bits.buffer)).decode('ascii')


def verify():
    packages(False)
    lines = list(prefixes())
    assert len(set(lines))==len(lines)==192
    data = ('\n'.join(lines)+'\n').encode()
    for name in ('java-2.3.0.jar','java-3.5.3.jar'):
        ret = check_output(['java','-Xmx128m','-cp',TMP/name,'CorePrefix.java'],input=data)
        strings = [b64decode(v).decode('utf8') for v in ret.splitlines()]
        assert len(strings)==192 and set(strings)=={'”±÷≤●∵◆↑‖'}
        print(name,len(strings),'prefixes all end in U+2016, required U+2225')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
