# A lower bound with two independent text positions

Fix any integer n ≥ 0 and take the exact Unicode string and raw bytes
from [orbit.example(n)](orbit.py). Use the [reader contract](PROJECTION.md)
of [emit.py](emit.py) and [read.js](read.js). For Model 2 versions 1–9,
10–26 and 27–40 respectively, **every accepted unpadded stream costs at
least the corresponding entry** of the following triple.

For n = 0 the bound is (796, 850, 870). For n ≥ 1 take the smaller
price in each column.

| Route | 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| Aligned | 790 + 231n | 844 + 246n | 864 + 258n |
| Shifted | 1126 + 184n | 1208 + 198n | 1258 + 210n |

The shifted route first wins at n = 8, 8 and 9. The route names
describe states forced at certain declaration boundaries. Neither is
a restriction on the candidate stream. The two readers can disagree
on the amount of text decoded at any intermediate step.

Use `PYTHONPATH=.deps:. python3 -B joint_floor.py` in the pinned
environment. The [Python checker](joint_floor.py) and
[JavaScript segment decoder](joint_floor.js) use only the given input
and reader rules to derive the bounds. See the [recorded replay](out/joint-floor.txt).
The emitted upper bounds are checked separately by [orbit.py](orbit.py).
Where a decoded symbol realizes the bound, its bit price is optimal
for its input and width band. To conclude that its version is minimal,
compare each smaller version's capacity at the prescribed correction
level with its own band bound. A price formula beyond version 40's
capacity does not imply that a physical QR exists there.

## Contract

Both pinned readers must return the original Unicode text and correction
level. The C++ reader must also return the exact concatenated raw bytes.
Use one valid Model 2 mode stream, with Numeric, Alphanumeric, Byte,
Kanji, subset-1 Hanzi and ECI. Exclude FNC1, structured append,
malformed data, normalization and detector or error-correction artifacts.
The only low byte in any payload here is 7C, outside the Alphanumeric
alphabet. Thus neither ASCII packing mode can occur. Checkpoints bound
the prices of these fixed inputs. They imply no general optimality of
a search algorithm or advantage for arbitrary pairs of readers.
Historical priority is unverified.

The argument uses zxing-cpp 2.3.0 in plain-text mode, Node 24.22.3
and @zxing/library 0.23.0. Source references in the
[projection proof](PROJECTION.md) give the conversion paths. The
[conversion library](source_eci.py) is compiled from the pinned source
archive. Its C++ reader flags permit straight-through single-byte and
Shift JIS handling. The replacement scalar is U+FFFD, absent from
every target. In particular, a conversion failure emitting U+FFFD
can never be repaired by subsequent blocks.

## First byte and allowed declarations

The payload starts with 80 and the text with €. The first data segment
must use Byte. In the absence of any ECI, the C++ fallback chooses only
Latin-1, Shift JIS or UTF-8 for Byte. If any ECI occurs, the C++ reader
clears all prior mode-derived assignments and treats any undeclared
prefix as Latin-1. Neither possibility works for the first byte. The
checker enumerates the allowed C++ scalar spellings on the first four
bytes and finds only 80 under 21, 23 and 24 for €. An explicit ECI
therefore precedes the first data segment. From this point there is
also no JS guessing.

The JavaScript checker enumerates registered labels in 0–899, the entire
accepted range. Effective values are 2–13, 15–18 and 20–30. Aliases
0, 1 and 170 map to 2, 3 and 27 in C++ and have the same JS names as
their counterparts. The lower bound charges at least 12 bits per
declaration, allowing the shorter spelling of an alias. JavaScript
rejects Byte for 0, 2, 25 and 30. The replay checks the unsupported
labels. A declaration on one of them is still allowed over native data.
Repeating the same assignment is allowed. Empty data segments and empty
declaration blocks can be discarded, keeping the last assignment
before each nonempty block. This leaves both plain-text outputs intact.

The C++ converter reads complete blocks between ECI declarations. It
keeps U+FEFF when decoding its UTF-8 bytes. Node strips a leading UTF-8
BOM on each Byte segment. Controls check these differing behaviors and
the checker finds no UTF-8 or UTF-16 BOM byte sequences in the family,
including across all joins. It never infers the JavaScript text of
a Byte segment by concatenating individual character conversions.

## Forced cuts for any number of repetitions

Write the paired input as head, n copies of a body and tail. The head
has 14 bytes and 8 Unicode scalars, a body has 12 bytes and 6 scalars,
and the tail has 50 bytes and 26 scalars. The body text and raw bytes
are

    癸癸帷帷帷癸
    B9 EF E1 A1 E1 A1 9B E7 E1 A1 E1 A1

Every cut immediately **before a body** must contain a declaration.
To prove this, `seam` temporarily ignores the JavaScript reader,
segment prices and even the requirement that consecutive C++ characters
share an assignment in the absence of a declaration. As in
[PROJECTION.md](PROJECTION.md), the permitted C++ codecs are stateless
and every successfully decoded scalar consumes one to four bytes. A
UTF-16 surrogate pair consumes four bytes. Enumerate every next C++
word matching the next target scalar.

After the head followed by a body, the only possibilities at byte 14
are 8 or 9 C++ scalars consumed, with the last scalar on 20. The
next scalar can only be B9 EF on 29. No reachable word straddles the
cut. At a body followed by another body, start with zero or one
scalar of the current body already consumed. The same calculation at
byte 12 gives 6 or 7 scalars consumed, last assignment 20 and next
assignment 29, again with no crossing. The tests include lookahead
into the following body, which supplies at least four more bytes.
Induction forces the cuts even when n is arbitrarily large. An ECI
necessarily ends the current data segment as well.

## The two text positions

Consider a raw window between forced cuts, or between such a cut and
an endpoint. At each declaration boundary retain the raw offset and
the numbers of Unicode scalars already matched in C++ and JavaScript.
For each state enumerate the next declared block by trying every
ending raw offset and every effective assignment. Decode that complete
block using the compiled converter and require its actual output to
match the next portion of C++ text. The assignment is constant over
the block. The C++ pass imposes no mode boundaries.

For each such block, independently enumerate every partition into
JavaScript data segments. Pass every candidate segment as a whole to
the installed parser routines. Native mode codes are reconstructed
from the C++ raw pairs using the valid QR ranges. This includes the
first Hanzi range A1–AA in full, so the JavaScript unpacker's different
row threshold is applied by the parser itself. A Byte segment uses
the declared label. Each segment advances only the JavaScript text
position. It may end inside a C++ scalar. The next declaration can
only occur after the entire block has matched on both sides, possibly
with unequal text positions.

Charge one declaration per block, all segment headers, eight bits per
Byte and thirteen per native cell. Add costs independently in each
width band. Retaining the minimum per state and band preserves every
necessary lower bound because all future legal extensions have the
same remaining text and bytes there. The finite windows have at most
88 bytes including the extra control, well within all count widths.
The first two windows use one following body of known text. A replay
assertion checks that no matching output could extend into unknown
text in either reader. For the final window require both positions to
finish exactly at the common end.

## Computed transitions

At each forced declaration, JavaScript has matched exactly the nominal
number of characters. C++ is either aligned or one character ahead.
These are all the reachable states. The two rows below give all three
prices at once.

| State | Head | Each non-final body | Last body and tail |
|---|---|---|---|
| Aligned | 170, 188, 190 | 231, 246, 258 | 851, 902, 932 |
| One ahead | 242, 266, 274 | 184, 198, 210 | 1068, 1140, 1194 |

No non-final body permits switching between the rows. Thus the lower
bound is the smaller of the two row sums, using the middle column
n−1 times. The zero-body case is a separate whole-input pass. A second
whole-input pass, for n = 2 without any prescribed cuts, gives
(1252, 1336, 1380), matching the formula.

| Repetitions | 1–9 | 10–26 | 27–40 |
|---:|---:|---:|---:|
| 17 | 4,254 | 4,574 | 4,828 |
| 34 | 7,382 | 7,940 | 8,398 |
| 45 | 9,406 | 10,118 | 10,708 |
| 49 | 10,142 | 10,910 | 11,548 |
