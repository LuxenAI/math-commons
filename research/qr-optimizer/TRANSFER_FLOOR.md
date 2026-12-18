# Forced declarations with a shared tail

Use the pinned readers and valid QR Model 2 streams in
[JOINT_FLOOR.md](JOINT_FLOOR.md). Require the same text and correction
level in both readers and the same full payload in C++. The following
lower bounds allow the readers to disagree at intermediate cuts.
Unpadded prices include all declarations and headers.

The two inputs in [test_inputs](transfer_floor.py) consist of a head,
n copies of the six-scalar body from [orbit.py](orbit.py), and a common
41-scalar tail. Both the text and raw bytes of each piece are fixed.
Head A has 12 scalars and starts with one euro sign. Head B has 17
scalars and starts with ten euro signs. For every n ≥ 0 the bounds are

| Head | Versions 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| A | 1695 + 184n | 1891 + 198n | 1957 + 210n |
| B | 1666 + 184n | 1836 + 198n | 1900 + 210n |

The first three text scalars and six bytes of the tail duplicate the
beginning of a body. We impose no declaration, data segment boundary,
or agreement on text position at the join to the tail.

## Measured version reductions

[Rebuild the examples](five_versions.py) with
`PYTHONPATH=.deps:. python3 -B five_versions.py`. The [replay](out/replay-edge.txt)
checks each saved PNG in both readers, including the level and all C++
bytes. Grid comparisons omit the quiet zone. For A at 42 copies the
previous expanded optimizer exceeds version 29-L by nine bits. The new
minimum fills version 25-L up to a single zero terminator bit.
The smaller version 24-L has only 9,392 data bits.

| Head | Copies | Level | Previous minimum | Paired minimum | Grid area saved |
|---|---:|---|---|---|---:|
| A | 42 | L | [30 at 13,057 bits](out/edge/A-42-L-previous.png) | [25 at 10,207 bits](out/edge/A-42-L-paired.png) | 27.07% |
| B | 46 | L | [31 at 13,888 bits](out/edge/B-46-L-previous.png) | [26 at 10,944 bits](out/edge/B-46-L-paired.png) | 26.36% |
| A | 27 | M | [28 at 9,187 bits](out/edge/A-27-M-previous.png) | [24 at 7,237 bits](out/edge/A-27-M-paired.png) | 23.27% |
| A | 17 | Q | [28 at 6,607 bits](out/edge/A-17-Q-previous.png) | [24 at 5,257 bits](out/edge/A-17-Q-paired.png) | 23.27% |
| A | 11 | H | [28 at 5,059 bits](out/edge/A-11-H-previous.png) | [24 at 4,069 bits](out/edge/A-11-H-paired.png) | 23.27% |

The [42-copy plan](out/edge/A-42-L-paired.txt) gives the Unicode
target, hex payload and exact ECI, mode and hex bytes of every segment.
These are synthetic test cases. The encoding depends on differences
between the two named readers. Interoperability on other scanners is open.

### How the endpoints were found

In a search with C++ one character ahead, the pending character tells
us what JavaScript must emit next. Try words for that character, keeping
the new C++ output as the next pending character. Track the previous
mode and assignment separately for the two constructions. This permits
an extra copy of a character to change the mode at low cost without a
fresh assignment. The search favored paths with low
258 times the new middle-width cost minus 198 times the estimated
previous wide cost. The two coefficients come from the prices of the
repeated body and cancel its contribution. This heuristic helped find
the head and tail. The proof below takes only the resulting text and bytes
as input and makes no assumption about the search.

## Proof

Run `PYTHONPATH=.deps:. python3 -B transfer_floor.py` in the pinned
environment. See the [recorded checks](out/transfer-floor.txt).
The checker uses the [joint segment decoder](joint_floor.js) and
[C++ block converter](joint_floor.py). As in the earlier proof, the
initial euro sign and 80 byte force a declaration before the first
data segment. The same treatment covers aliases, BOM handling and
assignments unsupported for Byte. Numeric and Alphanumeric are now
included. Their text equals the raw ASCII content. For k characters
their body prices are respectively ⌈10k/3⌉ and ⌈11k/2⌉.

The interface `transfer(head, body, tail)` takes three pairs of Unicode
text and bytes. At every cut just before a body, record the numbers
of scalars already consumed from that body by C++ and JavaScript,
in that order. For a proposed cut, `cut` matches every possible C++
scalar, permitting independent assignments for each. Its checks
exclude all words straddling the cut, and for every possible last
assignment require a change at the next word. This forces both a
declaration and a data segment boundary. A following body supplies
the four bytes of lookahead needed for the C++ test. A separate
guard ensures the known text suffices for both readers.

Within each window between mandatory declarations, try every C++
assignment that can decode the next scalar and every possible block
end from there. This first-word test uses the stateless successful
conversion property of [PROJECTION.md](PROJECTION.md). The full block
is decoded again. For each accepted block, enumerate all internal
data segmentations and actual JS segment outputs. There is no requirement
that C++ scalar boundaries match the JS segment boundaries. For the
same raw and two text offsets, keep the minimum in each width band.
Future choices depend only on those offsets at the next declaration.
The longest matched C++ block has eight bytes for A and twelve for B,
well below all count limits.

Within a fixed declaration, segment decoding is independent of
where the block will end. At fixed raw start, assignment and JS
position, compute the minimum at every prefix through the furthest
accepted C++ end. Segment lengths are positive, so an extension
cannot improve an earlier prefix. Read out only the prices at
accepted ends, retaining the C++ output offset specific to each.
This also lets overlapping blocks share JS segment queries.

The complete start and transition tables have just two states. Their
costs, one per width band, are

| Offsets | Head A | Head B | Each non-final body | Final body and tail |
|---|---|---|---|---|
| (0,0) | 400, 453, 463 | 242, 260, 262 | 231, 246, 258 | 1772, 1948, 2016 |
| (1,0) | 343, 393, 403 | 314, 338, 346 | 184, 198, 210 | 1536, 1696, 1764 |

Each non-final body preserves its state. For n ≥ 1 add the head,
n−1 non-final bodies and the complete last-body-plus-tail window.
The second row wins at n = 1 and has strictly smaller increments in
all three bands. A separate zero-body calculation gives the constants
in the bound.

### Comparison with the previous optimizer

In the earlier expanded grammar, every character on a declared path
is aligned in both readers. The leading euro sign rules out every
implicit guess. At each forced cut the first row therefore bounds
that grammar from below. Adding its columns gives A the intercept
(1941, 2155, 2221) and B (1783, 1962, 2020), both with increments
(231, 246, 258). A separate [packing bound](cuts.py) verifies each
intercept at zero and each saved example at its actual repeat count.

The [construction replay](five_versions.py) takes both segment plans
at six copies, checks the complete repeating sections and their joins,
and reprices every physically relevant repeat count at all three widths.
Each body starts on 29 and ends on 20, with the same assignment change
on both sides. Adding a copy preserves the two scalar offsets, so the
same tail works. Enumerating each count where the old price fits and
each correction level gives 448 comparisons. The greatest relative
saving among these two families is 1 − (117/137)² at A, 42 copies, L.

## Whole-input controls

The checker also runs each full input without imposing **any** interior
declaration cuts. Both results match the formulas.

| Head | Copies | Scalars | Bytes | Bounds by band | First possible L version | Bits left |
|---|---:|---:|---:|---|---:|---:|
| A | 42 | 305 | 605 | 9423, 10207, 10777 | 25 | 1 |
| B | 46 | 334 | 655 | 10130, 10944, 11560 | 26 | 16 |

Every earlier version fails its own width bound. A verified symbol
attaining the displayed middle price proves both bit and version
optimality for that input at L. This lower bound alone makes no
feasibility claim. Historical priority is unverified.

For other inputs the checker requires a forced first declaration,
the same leading euro test, provable body cuts, sufficient lookahead,
and offsets within the immediately following body. It checks that
every matching block fits within 255 bytes and requires a valid
zero-body endpoint. If any check fails there is no conclusion from
this reduction. The result does not extend automatically to every
choice of head, body or tail.
