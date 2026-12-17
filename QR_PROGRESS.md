# Smaller QR codes and four sharp bounds

A [new 828-byte test input](out/parallel-seam/yen-input.txt) drops
from [40-L](out/parallel-seam/yen-old.png) to
[29-L](out/parallel-seam/yen-new.png), saving **43.54%** of grid
area. The text, raw bytes and correction level stay fixed within
the comparison. The cost falls from 22,512 to **12,597 bits**.
Both parsing directions prove the minimum under the reader contract.
The previous input needed 12,605 bits. The new input is still **349
bits above 28-L**. See the [construction](PARALLEL_SEAM.md).

## What the new encoder can do

For [one 78-character input](out/core-triple-short/L-0.txt), changing
one word from Byte to Kanji reduces 2,601 bits to 2,592. This fills
[11-L](out/core-triple-short/L-0-kanji.png) exactly and shrinks the
[12-L grid](out/core-triple-short/L-0-byte.png) by **11.93%**. The
same input drops from 17-Q to 16-Q. The [direct encoder](core_encode.py)
now covers all [2,592 shortest pairs](CORE_TRIPLE_SHORT.md) in this
family. At least one level improves for 450 of them.

For a [separate fixed 84-character text](CORE_TRIPLE_ALL.md), the
whole-block parser proves optimality for **257,298,363** byte strings.
Of those, **32,498,414** save a version at one or more levels.

## Scope of the lower bounds

One [declared clean BMP core](CORE.md) must contain the isolated
ECI 20 block `81 61` when C++ has completed one more character than
JS. They must agree on the final text. With the largest such lead
exactly three, the [minimum is 151 raw bytes](CORE_TRIPLE_BYTES.md).
All **162** equality cases have exactly 78 characters. Exact fills
at 11-L, 13-M and 16-Q require at least 151, 151 and 152 bytes.
The [price table](CORE_TRIPLE_CAPS.md) proves all eight steps under
byte limits. An 18-H fit requires 165 bytes.

Separately, a [character-count proof](PARALLEL_WEIGHTS.md) certifies
the optimum on 52 large inputs. The smallest maximum absolute weight
that works for all 52 is nine. The proof checks 87 paths using integers.

These are synthetic examples and model-specific results. Both
zxing-cpp 2.3.0 Plain including byte recovery and @zxing/library
0.23.0 under Node 24.22.3 passed. Two Java ZXing versions disagreed
on the small examples and rejected the large ones. Camera performance
and [historical priority](PRIOR.md) remain unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
The core proof kit covers the first four commands. Use the fixed-input
kit or complete archive for the final two.

```sh
export PYTHONPATH=.deps:.
python3 -B core_encode.py out/core-triple-short/L-0.txt result.png --level L
python3 -B core_triple_bytes.py
python3 -B core_triple_short.py
python3 -B core_triple_caps.py
python3 -B parallel_seam.py
python3 -B parallel_weights.py
```
