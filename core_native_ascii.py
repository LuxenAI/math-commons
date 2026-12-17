"""Declared JS boundaries for a mixed native and ASCII automatic stream."""
from block_floor import valid
from core_native_align import add_bytes, native, reverse
from joint_floor import whole
from source_eci import single


def check():
    auto,declared = native()
    for a in range(0x81,0xff):
        assert single(29,bytes([a])) is None
        assert all(not valid(whole(29,bytes([a,d]))) for d in range(48,58))
    for i in range(32,127):
        c = chr(i)
        auto.add((c,c.encode()))
        declared[c] = {c.encode()}
    add_bytes(declared,ascii_words=True)
    assert all(declared[chr(i)]=={bytes([i])} for i in range(32,127))
    reverse(auto,declared,ascii_words=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
