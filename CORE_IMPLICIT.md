# Exact prices with and without ECI for the shortest euro cores

The [83-scalar classification](CORE_EURO_SHORT.md) gives 86,417,496
pairs of text and bytes across 44,506 texts. With the same
[two-reader contract](PROJECTION.md), **572,184** pairs admit a
smaller version at every correction level when automatic detection
is allowed. All other pairs need at least one ECI declaration.
The direct [encoder](core_encode.py) now distinguishes both cases.

| Input | Level | Best declared | Automatic |
|---|---|---|---|
| [162 bytes](out/core-implicit/L-13-8.txt) | L | [13, 2,974 bits](out/core-implicit/L-13-8-old.png) | [8, 1,519 bits](out/core-implicit/L-13-8-new.png) |
| [162 bytes](out/core-implicit/M-15-10.txt) | M | [15, 2,924 bits](out/core-implicit/M-15-10-old.png) | [10, 1,570 bits](out/core-implicit/M-15-10-new.png) |
| [162 bytes](out/core-implicit/Q-18-12.txt) | Q | [18, 2,942 bits](out/core-implicit/Q-18-12-old.png) | [12, 1,575 bits](out/core-implicit/Q-18-12-new.png) |
| [162 bytes](out/core-implicit/H-20-14.txt) | H | [20, 2,890 bits](out/core-implicit/H-20-14-old.png) | [14, 1,538 bits](out/core-implicit/H-20-14-new.png) |

The first grid shrinks from 69 × 69 to 49 × 49, saving 49.57%
of its area before the quiet zone. The fourth input supplies the
[repeating construction](CORE_CYCLE.md). The advantage here comes
from the change in permitted declarations. Existing software already
supports some implicit routes. See [prior work](PRIOR.md).

## Declared branch

The first raw byte A1 cannot spell the first target ” in Latin-1,
so the first declaration must precede all data. Apply the
[whole-block proof](CORE_FAMILY.md) to every text. Allow the two
readers to reach different text positions and consider raw offsets
inside words. Construct every extendible C++ assignment block, parse
its possible segments through the JS decoder and work backwards
from matched text ends. Inspect every surviving choice reachable
from the start. All factor into the listed table words in the same
modes and assignments. Conversely the checker verifies the merged
segments and assignment runs generated from those words.

The [replay](out/replay-core-euro-all.txt) checks 238 assignment
and raw-block combinations, 1,017 JS bitstreams and 6,118,189
surviving choices. Every variable has fixed neighbors and different
raw options are prefix-free. Minimize the two adjacent transition
charges and payload for each variable independently. This exhausts
the declared branch without imposing any lead bound on competitors.

## Automatic branch

Without ECI the C++ reader uses Shift JIS for Kanji and GB18030
for Hanzi. It guesses the encoding of all Byte data concatenated in
order, choosing among Latin-1, Shift JIS and UTF-8. JS guesses each
Byte segment separately. See the pinned source in
[the decoder model](PROJECTION.md) and the [guess test](guess.py).

[The checker](core_implicit.py) considers 530 windows of up to three
consecutive rows. At each true position it tries all possible first
one to four bytes of the allowed continuations. Every C++ reading of
the next scalar consumes exactly one table word. The windows suffice
because no two one-byte words are adjacent and four bytes cover a
scalar. No tested prefix is a BOM and all targets are non-ASCII.
Induction forces the boundaries, even allowing an independent Byte
guess per character. At position 15 the byte A1 must give ｡, forcing
the common C++ guess to Shift JIS.

Of the 84 compatible scalar and byte pairs, 80 permit native mode.
The possible mode sets are Hanzi alone, Byte alone and Byte or Kanji.
The verifier checks the native cells directly. It tries all 172
possible Byte segments in the installed JS parser. Exactly 151 give
the intended text. Every failure diverges inside the interval, so
later segments cannot repair the first failure. Dynamic programming
tries every Byte and Kanji endpoint including adjacent Byte splits.
Hanzi-only runs can be merged. Initially ignore the global C++ guess
to obtain a lower bound, then check it on the concatenated Byte
data of each selected minimum in all bands.

The cut after word 33 separates a fixed Hanzi 典 from 鉉 in Byte or
Kanji. No segment can cross. The declared page correction at that cut
is constant. There are 24 left choices and 23,841 right choices.
Their product yields 572,184 pairs in [4,019 price rows](out/core-implicit/prices.csv).
The implicit prices are all below 2,553 bits. The declared minima in
the three bands are 2,553, 2,720 and 2,830 bits. Among the eligible
pairs the lowest declared middle price is 2,729. Thus the 64 declared
19-H fits retain their exact prices. The [log](out/replay-core-implicit.txt)
includes all 15 version transitions and one rendered pair per transition.

## Reader controls and replay

All 46 PNGs across these 15 pairs, the four [cycle pairs](CORE_CYCLE.md)
and four [new suffix pairs](CORE_SUFFIX.md) passed zxing-cpp 2.3.0 Plain with exact
bytes and @zxing/library 0.23.0 on Node 24.22.3 with matching text
and correction level. The [additional checks](out/replay-reader-implicit.txt)
gave the following results. Java and @nuintun received sampled module
matrices. These are digital checks without camera distortion.

| Reader | Declared text and level | Automatic text and level |
|---|---:|---:|
| zxing-cpp 2.2.0, 3.0.0 and 3.2.2, each with exact bytes | 23/23 | 23/23 |
| ZXing Java 2.3.0 and 3.5.3, each | 0/23 | 0/23 |
| @nuintun/qrcode 5.1.0 | 23/23 | 0/23 |

Use the [pinned setup](CORE_ORDER.md#replay). Run the optional
reader controls with CPython 3.12 on x86-64 Linux and Java after
generating the cycle images. The fetch command downloads the six
hash-pinned public packages.

    export PYTHONPATH=.deps:.
    python3 -B core_euro_short.py
    python3 -B core_euro_all.py
    python3 -B core_implicit.py
    python3 -B core_cycle.py
    python3 -B core_suffix.py
    python3 -B core_encode.py out/core-implicit/L-13-8.txt result.png --level L
    python3 -B -m unittest test_core_implicit
    python3 -B reader_prior.py fetch
    python3 -B reader_prior.py implicit
