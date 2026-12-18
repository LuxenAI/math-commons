# Mixed native data force the same JS word boundaries

Take an accepted automatic QR stream using any mix of Kanji and
subset-1 Hanzi, with both readers returning the same clean text.
Use the [automatic alignment assumptions](CORE_AUTO_ALIGN.md).
Consider any second accepted stream with at least one ECI declaration,
the **same Unicode text** and the **same concatenated C++ raw bytes**.
Allow every mode from the [reader model](PROJECTION.md), including
Byte, and allow arbitrary intermediate disagreement between readers.

**Every JS scalar in the second stream consumes precisely the two
bytes of the corresponding automatic cell.** This leaves the declared
modes and assignments free. The C++ scalar boundaries in the second
stream may differ.

## The word tables

The [checker](core_native_align.py) enumerates every legal cell using
the [installed JS parser](joint_floor.js) and the pinned C++ converter.
Each clean automatic cell yields a single scalar in each reader.
In particular, no cell contains a digit byte that could start or
continue a four-byte Chinese encoding. The common table has 13,989
scalar and byte pairs over 10,416 scalars. Every byte is at least
40 hexadecimal. None of these scalars is U+FEFF or a packed ASCII
character.

For any declared route the first nonempty data must follow an ECI.
Otherwise C++ reads the initial data as Latin-1. The checker finds
no common cell whose first byte alone reads as its scalar under 3.
A JS Byte segment under 26 could drop a leading UTF-8 BOM. Its first
byte EF cannot be a continuation of an unfinished C++ UTF-8 character,
so C++ would retain U+FEFF. This rules out BOM deletion even if C++
has a different text position at that segment boundary.

Construct the declared JS table without imposing the C++ assignments
or their switch costs.

* Start from 14,079 clean native JS pairs, retaining all readings of
  cells that disagree with C++ in automatic mode.
* Check the registered single-byte encodings, aliases and unsupported
  Byte labels as in [the two-reader model](JOINT_FLOOR.md).
  Canonical UTF-8 contributes the spelling of each scalar.
* The other multibyte JS labels are 20, 28 and 29. Try every one-byte
  reading and every pair starting at 80 hexadecimal or higher. ASCII
  starts always stand alone. Node's label for 29 admits GB18030,
  but every four-byte spelling needs digit bytes, absent throughout
  the payload. For every clean two-scalar result on a pair, the actual
  JS output equals the two singleton readings concatenated. This tests
  9,954 pairs on 20, zero on 28 and 96 on 29. No one-cell Big5 expansion
  is needed under the pinned reader.

Restrict the resulting table to the common automatic alphabet. There
are 34,868 distinct declared pairs. Since every target scalar is
in the BMP, all these words have one through three bytes.

## The reverse comparison

Process equal text suffixes from right to left. Let p be the extra
prefix of the declared bytes for the suffix already processed.
Initially p is empty. Choose an automatic word x and a declared
word y for the next scalar. The new residual r must satisfy

    y p = r x

with juxtaposition denoting concatenation. A step with y p shorter
than x could also require tracking an excess on the automatic side.
This can happen only with p empty and y a single byte, since x has
length two. The table has no such y equal to the last byte of its x.
This proves the direction of comparison at every step.

When p is empty, an unchanged word leaves it empty. The only possible
first unequal pair scanning from the right is 亥 as BA A5 in the
automatic stream and E4 BA A5 in the declared stream, leaving E4.
Close the transition relation without a depth or residual length cutoff.
There are 16 reachable residuals including empty, and 26 transitions
after omitting unchanged words at empty. No transition from nonempty
returns to empty. Equal complete raw bytes require an empty final
residual, proving the claim.

## Replay

With the [pinned dependencies](CORE_ORDER.md#replay), run from the QR lab root.

    PYTHONPATH=.deps:. python3 -B core_native_align.py

The [replay log](out/replay-core-native-align.txt) lists every
nonempty residual and the table sizes.
