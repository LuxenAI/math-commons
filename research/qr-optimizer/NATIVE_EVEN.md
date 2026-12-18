# Exact periodic savings depend on the parity of the lead

Use the 13,976 strict native cells, a declaration on both sides and
the cyclic cost convention of [the constant-lead proof](NATIVE_PERIOD.md).
The two plans preserve text and raw bytes. The aligned price requires
a common C++ and JS boundary at every word. The competing price
allows a fixed positive completed C++ lead q throughout the period.
Use the same middle or wide widths for both prices.

**The maximum cyclic saving per cell is 12k/(k + 1) bits**, where
k = 4q for odd q and k = 2q for even q. This is an exact local
period result. The period begins and ends in the same nonempty queue.
For arbitrary q it does not require an entry from or return to the
empty queue. At q = 4 a verified full QR realizes the maximizing
period between fixed ends.

| q | k | Maximum bits saved per cell |
|---:|---:|---:|
| 1 | 4 | 48/5 |
| 2 | 4 | 48/5 |
| 3 | 12 | 144/13 |
| 4 | 8 | 32/3 |
| 5 | 20 | 80/7 |

## An even lead limits alternation

The [rank proof](NATIVE_PERIOD.md) applies to every fixed q. Within
a run of one assignment, there is a specified mode that occurs at
most twice on each residue class modulo q. Consequently the number
of internal changes of mode in a run of length b is at most 4q.
It is also at most b − 1. Internal changes can save at most 12 bits
each and changes of assignment cannot contribute positive gain.
A single assignment throughout the period cannot save bits.

For odd q these facts give the stated upper bound directly.
Suppose q is even. An alternating string of length 2q + 2 in one
run is impossible. One of its first two positions uses the bounded
mode. The positions q and 2q later use the same mode on the same
residue class, which would give three occurrences.

The number of internal changes is therefore at most

* b − 1 when b ≤ 2q + 1,
* b − 2 when 2q + 2 ≤ b ≤ 4q + 1,
* 4q when b ≥ 4q + 2.

Each is at most b × 2q/(2q + 1) in its indicated range. Summing
over runs gives the sharper even bound.

## A construction for every q

Use three characters in order, 圉 璋 隹. Each has a Kanji spelling
aligned only on 20 and a Hanzi spelling aligned only on 29. The
[checker](native_even.py) verifies the following additional readings.

* On 20 the Hanzi spelling moves one step to the right, whenever
  there is a next character. Kanji stays put.
* On 29 the Kanji spelling moves one step to the left, whenever
  there is a previous character. Hanzi stays put.

Start the queue with q copies of 圉. To process a cell, remove
the first character, spell it in the indicated mode, and append
the C++ reading to the back of the queue. Write K for Kanji and
H for Hanzi.

For odd q use a run of length 4q + 1 on 20 alternating K,H and
ending in K. The H positions represent every residue modulo q twice
because the step two is invertible modulo q. All queue entries thus
reach 隹. Repeat with the modes exchanged on 29. The queue returns
to its initial state. Each run saves 12 times 4q bits.

For even q use two successive copies of the alternating string of
length 2q + 1 starting and ending in K, both on 20. Within the
first copy every other residue modulo q receives two H positions.
The second copy starts one residue later and covers exactly the
rest. Again all entries reach 隹. Exchange K and H for the run
on 29. The two runs together make a period of 8q + 4 cells.
Each run has 4q internal mode changes and the two page boundaries
also change mode, attaining the even bound.

## Without a prescribed lead

Over local cyclic plans allowing any lead, even one which varies,
the **supremum is 12 bits per cell**. Every edge saves at most 12
bits, and the odd constructions approach this limit. Equality would
require a change of mode on every edge with one assignment throughout.
An assignment with one output per word has fixed completed lead
and is covered above. A single-byte encoding gives two characters
per word and cannot close. UTF-8 gives at most one non-ASCII character
per two new bytes, even with a pending prefix. Closure would again
force one per step. The remaining encodings consume one cell per
character by [the native transition argument](CORE_NATIVE_SHIFT.md).
Thus no finite cycle attains 12.

There is also a sharp limiting ratio. For n cyclic cells let r be
the number of mode changes. If r is positive, exactly half start
each mode. Standard aligned assignments give an upper bound X on
the minimum aligned price, and the shifted reading costs at least Y.

| Widths | X | Y | Infimum of shifted / aligned |
|---|---:|---:|---:|
| Middle | 13n + 28r | 13n + 16r | 29/41 |
| Wide | 13n + 30r | 13n + 18r | 31/43 |

The ratio Y/X is smallest at r = n. The odd constructions alternate
everywhere, force the aligned pages, and pay only two additional ECI
charges per period in the competing reading. Their length tends to
infinity with q. These are formal cyclic rates, without QR capacity
limits or a general closure claim.

## An actual lead-four shift

The [word list](native_period_36.txt) uses the additional chain
怫 鬻 褶. The 125-cell prefix reaches the queue 圉圉怫怫. The even
schedule has length 36, a multiple of four, so the two chains return
to their original positions. It saves **384 bits per turn**. After
nine turns the 226-cell suffix closes the shift. The whole route
never exceeds four completed characters of lead.

For this [675-character input](out/native-even/input.txt) the exact
[aligned image](out/native-even/aligned.png) takes 22,547 bits at
40-L. The [best declared image](out/native-even/best.png) takes
22,283 bits at 39-L. The [solver](native_exact.py) verifies the
second minimum without a lead cap. The two images pass all eight
reader builds. The entry and exit costs leave the previous
[area result](NATIVE_PEAK.md) ahead.

With the [pinned dependencies](CORE_ORDER.md#replay) run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_even.py

The [replay](out/replay-native-even.txt) checks the rank table, both
chains, the construction for q = 1 through 64, the full witness
and both pinned readers. The [other six reader checks](out/replay-hanzi-readers.txt)
run through `hanzi_readers.py` with cached reader packages.
