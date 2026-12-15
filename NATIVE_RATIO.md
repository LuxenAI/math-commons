# A sharp rate bound when C++ stays one scalar ahead

Consider a fixed text and raw byte period appended n times between
fixed ends. Let Xᵢ(n) be the minimum unpadded [original optimizer](optimize.py)
price with expanded tables. Let Yⱼ(n) be a paired price subject to
the conditions below. Indices 0, 1, 2 refer respectively to widths
for versions 1–9, 10–26 and 27–40. Use the count-relaxed cost model
of [the price proofs](BRIDGE.md) when taking limits. Capacities and
count limits still apply to physical symbols.

**For every pair of width bands, the smallest possible limiting
ratio Yⱼ/Xᵢ is Bⱼ/Aᵢ**, where

    A = (385, 410, 430)
    B = (291, 314, 334).

More precisely, the limit inferior is at least this value. The same
ten-cell example attains all nine limits.

| Original widths | Paired 1–9 | Paired 10–26 | Paired 27–40 |
|---|---:|---:|---:|
| 1–9 | 291/385 | 314/385 | 334/385 |
| 10–26 | 291/410 | 157/205 | 167/205 |
| 27–40 | 291/430 | 157/215 | 167/215 |

For example, at the middle widths the greatest asymptotic saving
in this class is 48/205, about 23.41%. These are bit rates.
They do not bound finite grid ratios or establish historical priority.

## Exact class

Use the [pinned reader rules](JOINT_FLOOR.md). Both readers must return
the same complete Unicode text and level, and C++ must also return the
prescribed raw bytes. The period consists of a nonempty circular list
of cells. A cell contains one non-ASCII BMP scalar c allowed by
`mappings.clean`, excluding U+FEFF and U+FFFD, and its prescribed
nonempty byte word x. Require a declared spelling of that very pair
in the original expanded grammar. The fixed ends must also admit
declared original spellings independently.

Within the paired periodic portion each word must be one native cell
or a Byte unit contained in a single segment. JS decodes x to c.
Under the active explicit assignment C++ decodes x to exactly the
**next** scalar in the circular list. These are complete units for
each decoder and must also decode that way individually. Adjacent
units can share a segment. Transition costs can vary between copies.
A bounded number of cells at either end may use other arrangements,
which changes the asymptotic calculation by only a constant.

The one-scalar condition applies at every word. In particular
[pulse.py](pulse.py) advances by two and falls outside this result.
The bound also excludes arbitrary movement of byte boundaries between
the two decoders. A direct [whole-input bound](TRANSFER_FLOOR.md)
can cover a wider set of streams for a specific input.

## Building the finite graph

Run `PYTHONPATH=.deps:. python3 -B native_ratio.py` in the replay
environment. The [checker](native_ratio.py) regenerates all potentials
and checks every inequality with integers. See the [replay](out/native-ratio.txt).

Enumerate every allowed scalar and keep every word with at least one
positive assignment from `offers`. For each one- or two-byte word try
every effective C++ assignment with the pinned [converter](source_eci.py).
For JS use the [whole segment parser](joint_floor.js) for Byte, and
also Kanji and subset-1 Hanzi when the length is two. Keep an edge
from c to d when JS outputs c and C++ outputs a single permissible d.
Thus even a native cell on a nonstandard assignment is tried. ECI
aliases reduce as in [JOINT_FLOOR.md](JOINT_FLOOR.md). Three-byte
words in the aligned catalogue are all UTF-8. Only UTF-8 in the
effective set can give one valid C++ scalar from three bytes.
They supply Byte self-loops. The catalogue has no longer words.

There are 75,176 distinct raw words and 128,905 edges. A repeated
circular walk lies in one strongly connected component. The 92,582
self-loops in singleton components are directly copyable in their
own assignment and mode, replacing 27 by 3 if necessary. This
replacement cannot increase declarations or mode openings. For every
band pair the checker tests the claimed ratio on a standalone header
and minimum data charge in each mode. Extra body bits and ECIs add
equal charges in both bands. This proves the singleton cases.

The other components have sizes 2, 3, 4, 6 and 7 with multiplicities
860, 32, 1, 1 and 1. They contain 10,061 internal edges.

## A feasible aligned copy

For each internal edge choose an aligned label consisting of assignment
and mode. Prefer Kanji on 20, then Hanzi on 29, then Byte with the
paired assignment. The checker verifies both this choice and a Byte
choice on the same aligned assignment for every edge. This determines
an upper bound on the original minimum even if another segmentation
wins. The exclusion of U+FEFF avoids a new UTF-8 segment starting
with a BOM.

A state retains the entire last edge. At narrow original widths a flag
also records whether this cell opened an aligned Hanzi segment.
A transition appends an edge beginning at the previous destination.
On both sides pay the data bits, 12 for an assignment change, and
the appropriate mode header on any change of assignment or mode.
When leaving a newly opened aligned Hanzi run after just one cell,
subtract one from the aligned charge. Replacing that singleton by
Byte costs 12 + 16 instead of 16 + 13 before ECIs. Further merges
can only lower cost. Let x and y be these aligned and paired charges.
The paired charge ignores unnecessary splits and extra declarations.

## Integer potentials

For each component and band pair the checker assigns an integer p
to every state. On every transition from u to v it verifies

    Aᵢ y − Bⱼ x + p(u) − p(v) ≥ 0.

The code finds p by relaxing difference constraints, starting at
zero. Verification of the final inequalities suffices. Potentials
cancel around any cycle. Along an open walk only two bounded endpoint
values remain. Thus AᵢYⱼ ≥ BⱼXᵢ − O(1), since the aligned copy
bounds Xᵢ from above and the fixed ends have bounded cost.
The nonempty repeated payload forces Xᵢ to grow at least linearly.
Division gives the lower bounds.

## Equality

The repeating words are

    怫怫鬻鬻褶褶褶鬻鬻怫
    9C87 E2F6 E2F6 E5F7 E5F7 F1DE E5F7 E5F7 E2F6 E2F6

Each old cell requires alternating assignments 20 and 29. The fixed
head forces a declaration and its raw cut is unique even if assignment
constraints are ignored. The checker matches every possible word,
including potential crossings. On each period the only matches are
the listed words, with at most a Byte alternative on the same
assignment. Thus the original price per period tends to A. Only
the two exterior openings may be affected by joining fixed ends.

For the paired walk use 20 on the first five cells and 29 on the
remaining five. Alternate Kanji and Hanzi starting with Kanji. At
narrow paired widths replace the three Hanzi cells on 29 with Byte.
The checker verifies these graph edges form a cycle of weights Aᵢ
and Bⱼ for each band pair. It also checks that fixed ends exist by
applying [the declaration-cut calculation](TRANSFER_FLOOR.md) after
absorbing the first period into the head. The two states are aligned
and one scalar ahead. They admit no switch within any full interior
period, and their respective increments are A and B. The one-ahead
state has both an entry and a completion. Inserting the displayed
cycle between these fixed ends preserves the required text and bytes.

At 24 copies, both readers confirm an original 28-L symbol at 12,180
bits and a paired 25-L symbol at 9,801 bits. The direct three-band
bounds on that paired input are 9,097, 9,801 and 10,377 bits.
