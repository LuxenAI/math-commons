# Exact QR prices at the 78-scalar minimum

Under the [declared clean BMP model](CORE.md), require the isolated
`81 61` event on ECI 20 with C++ one completed scalar ahead of JS.
Let the greatest completed lead anywhere in the core equal three.
The [shortest such core](CORE_TRIPLE_LENGTH.md) has 78 scalars.

At exactly this length the minimum payload is **151 raw bytes**.
The exact minimum unpadded prices are **2,412, 2,554 and 2,662 bits**
at the three QR count widths. The table shows two inputs with the
same scalar count and peak.

| Input | Bytes | Versions 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|---:|
| [Fewest bytes](out/core-triple-price/narrow.txt) | **151** | **2,412** | 2,566 | 2,672 |
| [Fewest bits at middle and wide widths](out/core-triple-price/minimum.txt) | 152 | 2,414 | **2,554** | **2,662** |

At middle widths, every 151-byte solution costs at least 2,566 bits.
One more byte therefore saves exactly **12 bits** at the optimum.
The narrow-width values price segments using the corresponding
headers. No narrow version has enough room for these inputs. The
[151-byte image](out/core-triple-price/narrow.png) uses 11-L.

## The version cost of requiring minimum length

The [unrestricted-length result](CORE_THREE.md) allows 18-H. At
78 scalars, 18-H is **50 bits short** and 19-H is optimal. The other
three levels keep their unrestricted version minima. One input attains
all four of the following bounds.

| Level | Previous capacity | Minimum at 78 scalars | Capacity | Spare bits |
|---|---:|---|---:|---:|
| L | 2,192 | [11-L](out/core-triple-price/minimum-L.png) | 2,592 | 38 |
| M | 2,320 | [13-M](out/core-triple-price/minimum-M.png) | 2,672 | 118 |
| Q | 2,360 | [16-Q](out/core-triple-price/minimum-Q.png) | 2,600 | 46 |
| H | 2,504 | [19-H](out/core-triple-price/minimum-H.png) | 2,728 | 174 |

These bounds concern this core model and the pinned readers.
Historical priority is unverified.
The [first 18-H fit](CORE_TRIPLE_CURVE.md) is at 84 scalars.
At 83 scalars the lower bound exceeds capacity by six bits.

## Enumerating all shortest routes

The [length calculation](core_triple_length.cpp) rules out reaching
three on the approach within 78 scalars. Equality therefore forces the
opening ”, the unique seven-step approach, the isolated event,
a 66-step bridge reaching three and the forced three-word ending.

Split the bridge after 34 steps. At a meeting, both breadth-first
searches retain the ordered queue and the unfinished prefix. Each side
has its own flag recording whether it has reached lead three. The
only minimum-distance meeting has **解** as its queue and `E8 90` as
its unfinished UTF-8 prefix on assignment 26. The forward flag is
set and the reverse flag is clear.

The [bridge traversal](core_triple_price.cpp) starts there and traces
both sides back to their respective endpoints. At each step it keeps
every valid edge that decreases the stored distance by one, checking
both possibilities for the prior flag. Every half of a shortest route
must be shortest for its endpoint and flag. Otherwise replacing it
would preserve the required peak and shorten the complete route.
The ordered pruning used in the length calculation keeps every state
on any such path to the cut. Conversely the two halves can be joined
at the common state, with the flags fixed as above.

After duplicate transitions are combined, the layered graph has
**104 edges and 60 paths** of decoder states. All end at 豈. This
counts state sequences before selecting assignment, mode and spelling.

## Restoring prices

The [checker](core_triple_price.py) restores every label of each edge
from the same declared word tables used in the length proof. A copy
rotation also admits the aligned copy catalogue and canonical UTF-8.
No bridge edge reads an ASCII character in the QR alphanumeric
alphabet, so packed character groups never arise. The fixed approach
and ending have unique spellings. The event allows either Byte or
Kanji under the required assignment, and neither adjacent word uses
that assignment.

For each decoder state and most recent assignment and mode, keep the
least cost of reaching that combination. Add 12 bits when the
assignment changes, the mode header including its count field when
either component changes, and the actual payload bits of the word.
The payload is eight bits per Byte octet and 13 bits per Kanji or
Hanzi character. Even 78 three-byte words fit the narrowest Byte
count field. Future costs depend only on the retained information,
including across the meeting and the fixed closing words.

For the byte bound, minimize the ordered pair of total raw bytes and
middle-width bits. This also gives the best middle-width price among
all byte minimizers. The checker independently verifies every JS word
and complete segment, the C++ assignment blocks, alignment and
peak conditions, and the prices of both witnesses. Both pinned readers
decode the generated symbols, and C++ returns every prescribed byte.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) with a C++17
compiler and the length checker sources. Run from the project root.

```sh
PYTHONPATH=.deps:. python3 -B core_triple_price.py
```

The [recorded run](out/replay-core-triple-price.txt) rebuilds the
distance tables and the complete shortest-path graph. The two segment
lists are available for the [byte minimum](out/core-triple-price/narrow.segments)
and the [middle-width bit minimum](out/core-triple-price/minimum.segments).
