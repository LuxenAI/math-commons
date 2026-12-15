# A full pulse needs 91 characters and 172 bytes

Allow any rotation of the [12-cell pulse](PULSE.md). A declared
paired route containing one such pulse needs at least **91 Unicode
scalars and 172 raw bytes**. At exactly 172 bytes the largest
middle-width bit saving is **26 bits**. No such plan can reduce the
grid there. The shortest grid reduction is **91 scalars and 173
bytes**, attained by one input at L, M and Q. At H the
[91-scalar minimum](PULSE_COMPACT.md) needs at least 178 bytes.
A [92-scalar example](PULSE_HIGH.md) achieves the sharp H byte
minimum of 174.

The count bounds allow **any completed lead**, interrupted C++
characters, all five data modes, and all 7,117 JS Hanzi cells at
entry and exit. They concern a specified mechanism. Other QR
constructions may save space on shorter inputs.

| Scalars | Bytes | Level | Expanded → paired | Unpadded bits | Area saved |
|---:|---:|---|---|---|---:|
| 91 | 172 | L | [13](out/pulse-reach/172-L-previous.png) → [13](out/pulse-reach/172-L-paired.png) | 3,007 → 2,981 | 0% |
| 91 | 173 | L | [13](out/pulse-reach/173-L-previous.png) → [12](out/pulse-reach/173-L-paired.png) | 2,975 → 2,915 | 11.26% |
| 91 | 173 | M | [15](out/pulse-reach/173-M-previous.png) → [14](out/pulse-reach/173-M-paired.png) | 2,975 → 2,915 | 10.12% |
| 91 | 173 | Q | [18](out/pulse-reach/173-Q-previous.png) → [17](out/pulse-reach/173-Q-paired.png) | 2,975 → 2,915 | 8.79% |
| 91 | 178 | H | [20](out/pulse-reach/178-H-previous.png) → [19](out/pulse-reach/178-H-paired.png) | 2,930 → 2,720 | 8.08% |
| 91 | 180 | M | [15](out/pulse-reach/180-M-previous.png) → [13](out/pulse-reach/180-M-paired.png) | 2,936 → 2,666 | 19.70% |
| 97 | 181 | M | [16](out/pulse-reach/181-M-previous.png) → [15](out/pulse-reach/181-M-paired.png) | 3,360 → 3,204 | 9.63% |
| 97 | 181 | H | [22](out/pulse-reach/181-H-previous.png) → [21](out/pulse-reach/181-H-paired.png) | 3,360 → 3,204 | 7.47% |

Each row uses identical Unicode text, raw bytes, level and
[two readers](JOINT_FLOOR.md) in the two encodings. All six
91-scalar rows encode the same text with different raw spellings
for different byte counts. Savings use
the module grid without quiet zone. For example the
[173-byte plan](out/pulse-reach/173-L-paired.txt) spells one
middle dot as A1 A4 inside a Hanzi segment. In the 172-byte
example that same dot uses B7 and its own Byte segment.
One later 蠑 also changes from F4 C6 to E5 BC.
The [witness checker](pulse_reach.py) verifies both readers on
all sixteen PNGs. It also checks all width prices independently
with the [expanded cut test](cuts.py) and [paired whole-window
test](TRANSFER_FLOOR.md). Historical priority is unverified.

## Model and phases

Use the clean [paired declared model](paired.py) of the
[queue proof](QUEUE_FLOOR.md), without U+FEFF or U+FFFD. X denotes
the [expanded](optimize.py) minimum and Y the cost of a paired
plan using the pulse. A pulse starts with C++ at a character
boundary, two completed characters ahead of JavaScript. Its queue
is the first two characters of a rotation of

    ·←·∩·℃·⊥·￥·＄

JavaScript consumes the twelve corresponding Hanzi words. Use
assignment 30 except on ℃, which uses 28. The C++ output is the
list rotated forward two places so the initial queue returns.
Take the entry and exit within the excursion containing this
pulse, from the last joint alignment before it to the first
joint alignment after it. Any other data add to the lengths.
For the specific phase starting at ·⊥, the sharp minima are
**97 scalars and 181 bytes**, attained together in the last
two rows. The [entry minima](PULSE_HEAD.md) for that phase are
32 scalars and 52 bytes.

For the all-phase proof number the phases from zero at ·←
to eleven at ＄·. One can advance the queue a step using the
prescribed Hanzi word. For a dot one can instead use B7 as
Byte on 3, costing only one raw byte. All these steps end on
complete boundaries and can open their own assignments. Write

    b(j) = 3 floor(j/2) + (j mod 2).

This is the length in bytes of the first j steps with these
one-byte dots, so b(11) = 16. The searches below certify

* Entry to ＄· costs at least 37 scalars and 59 bytes.
* Exit from ·← or ·⊥ costs at least 53 scalars and 105 bytes.

If the pulse starts in phase j, extend its entry to phase
eleven by 11−j steps. Its original entry must therefore use at
least 26+j scalars and 43+b(j) bytes. Prepend j steps from
phase zero to its exit. The original exit needs at least 53−j
scalars and 105−b(j) bytes. Adding the 12 scalars and 24 bytes
of the actual pulse proves both all-phase bounds.

## No lead cutoff

Use all 1,203,932 [audited transitions](MULTI_LEAD.md). A state
stores the exact ordered completed queue and the unfinished
prefix with assignment. The first divergent ” on 15 leaves ±.
The [forced ending](BLOCK_FLOOR.md) consumes three cells for
豈比亥 or 姣比亥. Charge one unit per JS word in a scalar search.
In a byte search charge two per native cell, one per packed
character and the Byte length capped at two. At a complete
boundary any copying Byte or packed move may rotate the queue
at the least such charge. A singleton rotation can be dropped.
These are lower charges. Forgetting adjacent labels relaxes
declaration constraints.

For entry searches take the potential Φ to be zero. For exits
use the [scalar](depth_potential.txt) or [byte](raw_potential.txt)
weights of the [earlier length proof](SHORT_LEAD.md). Sum the
weights of all queued characters with multiplicity and the
unfinished prefix weight. On an edge of length l use charge

    k l + Φ(after) − Φ(before).

The [C++ verifier](pulse_reach.cpp) checks positivity on every
edge. Forward budgets include the initial potential, and reverse
budgets subtract the terminal potential. For example an exit
starts at the potential of its two characters. The reverse search
starts with the scaled length of the terminal triple minus the
weight of its incoming singleton. The two prices at any common
key sum to k times the total length.

| Search | k | Limit T | Forward F | Reverse B | Forward keys | Reverse keys |
|---|---:|---:|---:|---:|---:|---:|
| Entry scalars | 24 | 36 | 336 | 527 | 75,070 | 621,329 |
| Entry bytes | 16 | 58 | 400 | 527 | 62,295 | 36,567 |
| Exit scalars | 24 | 52 | 422 | 825 | 5,585,975 | 7,647,312 |
| Exit bytes | 16 | 105 | 570 | 1,109 | 24,242,188 | 17,957,747 |

For each search F + B + 1 = kT. At a common key retain the
least unscaled charge on each side. The potential there is
fixed so this also minimizes adjusted charge. Cut immediately
after the first edge taking the forward adjusted cost over F.
The remaining adjusted charge fits B. The verifier tests this
one extra successor on every expansion. If no such crossing
occurs, use the state at the entry goal or just before the
terminal triple. Its suffix fits B.

Count a contact only if the two unscaled lengths sum to at
most T. The first three searches find none. The fourth finds
three contacts across the extra step, all at 105 bytes. Trace
all minimizing paths from their adjacent keys to both ends,
retaining every edge that decreases the respective distance
by its own charge. A cheaper path to either side would give
a contact below 105, so every path at 105 is covered. No
omitted singleton rotation or discounted byte charge could
occur on a true 105-byte exit, since the relaxation would
then allow a cheaper path.

## Why the grid cannot shrink at 172 bytes

Recombine the 135 retained keys and restore all labels. The
maximum completed lead here is three, obtained as an output
of the search. The only retained move out of ·← is Hanzi on
15, producing the queue ←”¤. If j were positive, the prepended
exit steps in the all-phase proof would start with B7, a
contradiction. Hence j = 0. The 43-byte entry is forced.
Extending it six steps to ·⊥ with one-byte dots would give
52 bytes, whose [unique spelling](PULSE_HEAD.md) fixes its
prefix. There is no room for exterior data.

On this forced entry and pulse the aligned copy costs 1,509 bits
at middle counts. The two-position search requires at least
1,301 at middle counts and 1,189 at narrow counts, ending with
C++ exactly two ahead. The exit has no packed words, so narrow
Y is at least 1,189 + ceil(13·105/2) = 1,872, above 9-L.

For the remaining 105 bytes enumerate the 555 restored edges
using [normalized aligned costs](PULSE_HEAD.md), the paired
assignment and mode, and remaining bytes. Each step strictly
decreases that budget. Track separately the largest aligned
copy cost, least paired cost, and largest difference on one
path. At middle counts these are 1,498, 1,671 and −182.
Adding the prefix gives

    X ≤ 3,007,    Y ≥ 2,972,    X − Y ≤ 26.

For L, M, Q and H both endpoints of that bit interval fit
exactly the same first versions, 13, 15, 18 and 20 respectively.
This rules out a reduction at 172 bytes. The first example
attains 26 saved bits and the next three give reductions at 173.

Run `PYTHONPATH=.deps:. python3 -B -u pulse_reach.py` in the
pinned environment with a little-endian C++20 compiler. See
the [recorded replay](out/replay-pulse-reach.txt).
