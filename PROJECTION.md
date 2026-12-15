# A lower bound from two decoder projections

## Claim and scope

For a prescribed Unicode string T without U+FFFD and a prescribed byte
string R, let P be the minimum unpadded bit price of a QR Model 2 symbol
at a given count-width band that yields T in both pinned decoders and
R as the C++ reader's bytes. Count all ECI and segment headers. Use
standard Numeric, Alphanumeric, Byte, Kanji and subset-1 Hanzi with
standard valid pair ranges. No FNC1, structured append, changed text,
normalization, multiple symbols or malformed streams. Use the unmodified
reader paths in `emit.py` and `read.js`. The actual error correction level
determines the capacity, not the price of an individual data segment.

Then the number returned by `projection.floor(T,R,band)` is at most P.
The lower bound includes declared encodings and aliases outside the
optimizer's search space. In particular, the two readers need not agree
on Unicode boundaries at intermediate byte offsets. The optimizer is
absent from the calculation of the bound.

The three price bands correspond to versions 1–9, 10–26 and 27–40.
For each band the checker computes two bounds and takes their minimum.
They cover disjoint cases according to whether any ECI occurs.

## No ECI

The JavaScript decoder guesses each Byte segment's encoding from that
segment alone. Its Numeric and Alphanumeric output equals the relevant
ASCII bytes. It decodes native pairs with the mode-specific decoder.
The script uses the installed library's guess and decode methods directly.
It tests every possible ending offset of a segment from each reachable
raw offset. The second coordinate is the matched prefix length of T in
JavaScript UTF-16 code units. A transition can only append its actual
decoded text. For digits the Numeric price never exceeds Alphanumeric.

A valid Kanji pair has one Shift JIS lead and trail. A valid Hanzi pair
has one high and one low byte in the allowed subset. For QR rows A5–AA
the JavaScript Hanzi unpacker adds A6A1 rather than A1A1. The C++ reader
uses A1A1 there. The table accounts for that difference. Valid native
pairs decode independently in their respective double-byte codecs.
An unmapped pair producing U+FFFD is ineligible for T. This also justifies
rejecting a pair whose decoded text occurs nowhere in T. Endpoints that
are out of the actual count range are allowed as a relaxation.

Thus every no-ECI symbol supplies a path through the JavaScript table
of no greater cost. The C++ reader may further rule out paths. Ignoring
that requirement here can only decrease the minimum.

## At least one ECI

In zxing-cpp 2.3.0, the first explicit ECI clears mode-derived encoding
switches. The prefix is decoded in Latin-1, and subsequent decoding takes
place per declared block of raw bytes, independently of QR modes. See
`core/src/Content.cpp` methods `switchEncoding`, `ForEachECIBlock` and
`render`. The raw byte order is fixed by `core/src/qrcode/QRDecoder.cpp`.
Text conversion follows `TextDecoder.cpp`, `ECI.cpp` and the distribution's
`libzueci`. The verifier compiles that exact source from a SHA-256-pinned
release and uses the same two straight-through flags and replacement
character. The default is the plain-text, non-ECI-escaped output.

The JavaScript reader admits only its registered assignment values.
The script enumerates the whole accepted range 0–899. The C++ mappings
of 0, 1 and 170 reduce to those of 2, 3 and 27. All effective codecs are
stateless with one to four bytes per valid scalar. UTF-16BE supplementary
characters use four. No successful block can depend on error recovery
because it would emit U+FFFD. Enumerating every length 1 to 4 and every
effective ECI at the current offset therefore covers the next C++ scalar.
The converter may also offer spurious individual choices, which are safe
for the lower direction. An empty declaration block can be removed.
The first declaration and each change cost at least 12 bits. A declaration
of Latin-1 following a Latin-1 prefix may be dropped in this relaxation.

The price pass processes these scalar choices through a separate QR
mode and packing state **one raw byte at a time**. A declaration must start
a fresh data segment. Within an assignment, a segment may end inside a
C++ scalar. A native pair may cross a scalar boundary. It cannot cross
an ECI boundary or be unfinished at the end. Data increments are 4,3,3
for digits, 6,5 for Alphanumeric, 8 for Byte and 13,0 for a native pair.
The corresponding headers are added when entering a mode. Adjacent
same-mode pieces at one assignment can be joined in the relaxation.
Count limits are waived and packed rounding is subadditive. No ECI price
or header is charged twice.

The second pass also enforces these JavaScript constraints.

* A native pair must be capable of producing a substring of T, using the
  same tables as the no-ECI case. Position and multiplicity are ignored.
* Two adjacent pairs in the same native mode must produce adjacent
  JavaScript text. Once the first pair has closed, the second starts
  at a known byte index i. Look up both decoded strings at i−2 and i,
  and require their concatenation somewhere in T. The pair decoding
  rule above works within a single segment. A break
  between same-mode segments adds no text and each decodes its whole
  pair, so the requirement also holds across that break. No additional
  state is necessary since the previous pair comes from two fixed
  bytes of the payload. A change of assignment restarts the mode and
  may skip this test, which can only weaken the bound.
* A Byte segment cannot use a label that throws in the pinned Node
  TextDecoder. The checker verifies the rejected labels at runtime.
  Where the label is supported, even a Byte segment that decodes to the
  wrong text in JavaScript is allowed in this pass.

A path therefore exists for every actual explicit symbol. The state
records the C++ prefix length, byte offset, assignment, mode and phase.
At a common state a cheaper prefix can replace a dearer one in the
relaxation. Induction over the C++ prefix length proves the minimum
computed for this branch is a lower bound. The unrestricted Latin-1
prefix may even consume the entire string, again weakening the bound.

## Turning a bound into a proof

Take the smaller of the two branch bounds. If an independently emitted
and decoded PNG has exactly that price, it is optimal in the stated
reader model at that width. To prove minimal version, compare each earlier
version's own width bound against its capacity. This comparison includes
every earlier version. A symbol filling the available bits exactly is
legal because the terminator may be shortened to zero bits.

`python3 projection.py` replays the 20 checkpoint inputs.
`python3 projection.py --all` tests the expanded-price formulas over the
full finite families. `python3 replay.py` is the separate upper-bound
and PNG check. No conclusion here depends on the proposed cross-input
envelope or a claim of historical priority.

## An adjacency example

Run `python3 after_witness.py`. The final example in
[shift_witness.py](shift_witness.py) uses 57 Unicode scalars and
91 bytes. Its first 22 scalars include a marked dot and cost 465
narrow bits. The [crossing and recovery](AFTER_SHIFT.md) cost 546.
The complete narrow price is **1,011 bits**. This is a different input
from the 1,014-bit example and uses the same 31-scalar crossing.
The new proof is for the fixed input.

| Widths | Before adjacency check | After | Decoded construction |
|---|---:|---:|---:|
| 1–9 | 1,009 | 1,011 | 1,011 |
| 10–26 | 1,094 | 1,102 | 1,102 |
| 27–40 | 1,100 | 1,106 | 1,106 |

At Q this takes the same 91 bytes and text from version 13 to
version 9, reducing the side from 69 to 53 modules. At H it goes
from 15 to 11. At L and M the version pairs are 8 to 6 and 10 to 8.
The two readers verify both generated symbols at each level. Only
the C++ reader checks the raw bytes. This does not change the
smallest known grid for the crossing.
