# Zero data blocks in Model 2

The [length tests](LENGTH_PRICE.md) exposed an encoding error in
the pinned Python qrcode 8.2 dependency. A valid Numeric run can
produce an entire Reed–Solomon data block of zero bytes. The
polynomial divider in that release retains one leading zero for
such a dividend and calls glog(0). The failure first appeared in
a 10-L test.

In the [local encoder](emit.py) the ordinary path is unchanged
when all data blocks are nonzero. If any block is zero, handle
each block separately. The remainder of the zero polynomial
modulo the generator is zero. Give that block the prescribed
number of zero parity bytes. Use the library for each nonzero
block. Interleave by column in block order, skipping missing data
entries in shorter blocks, then interleave the parity columns.
No input byte, segment label or error-correction level changes.

Run `PYTHONPATH=.deps:. python3 -B zero_blocks.py` after
[setup](README.md). The [test](zero_blocks.py) reconstructs every
block and compares its systematic bytes with the original data.
For parity length k it evaluates each whole polynomial at every
power of 2 from exponent 0 through k−1, using independent binary
multiplication modulo 0x11D. All values must vanish. These k
distinct roots determine the k parity coefficients uniquely.

All 160 version and level layouts passed ordinary and all-zero
tests. The 148 layouts with more than one block passed both
alternations of mixed zero and nonzero blocks, for a total of
13,716 independently checked blocks. Both readers also decoded
[652 zeros at 10-L](out/zero-blocks/652-L.png). See the
[replay](out/replay-zero-blocks.txt).
