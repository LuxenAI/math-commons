# A stronger joint lower bound for the Kanji bridge

Use the [paired QR Model 2 comparison](README.md). Within each pair
keep the text, raw bytes and correction level fixed. Consider a forward
[positive interval](PRESSURE.md) with ordinary Hanzi H, native Kanji K,
shared Hanzi S including a marked dot, then a single declared singleton
assignment C through alignment. Each native group must be present.
Permit repeated dots, arbitrary low bytes within multibyte words, and
ASCII rotations on C only. Charge a strict spelling its length minus
one, discounting one for an eligible native pair. Write d for this sum.

**At least 25 native cells, 33 C words including ASCII, or nine d
are necessary.** This strengthens two coordinates of the earlier
[HKS32 bound](HKS32.md). It is a joint exclusion. Sharpness and
historical priority are open.

## Through three d at the first dot

Assume at most 24 native cells, 32 C words, and eight d. Use the
[previous start and overlap checks](HKS32.md). H leaves A6, AE or
B1 at zero d. The first S, when used instead of H, can produce only
the latter two departures and cannot continue on S. The
[direct C bound](ROUND_PRICE.md) reserves three d for C. Its
two-mark relaxation leaves pages 7 and 22 through **six** d.
The [replay](hks24.py) checks all four finite two-mark prices as
part of the earlier tail controls.

The [forward traversal](hks24forward.cpp) follows H K S through the
first marked dot, allowing three d. From a queue q, match the strict
word x against q followed by expanded pair y. When x borrows from y
it can borrow only its first byte, since the result must stay positive.
At fixed phase and queue, an earlier visit with no greater d permits
all continuations. With n cells and e excess left at most
2n + floor(e/2) strict bytes remain, as every triple costs two d.
If q already fills this allowance, it must include B7 or 50 since
every strict dot ends in one of those bytes.

Before admitting a new queue, parse its known bytes with a trie.
Allow a word on the current or any later phase at every step. Keep
the cheapest ordinary word and cheapest marked dot separately for
each strict spelling. Spend one cell and its d at a time. Accept a
dot within the budget or any match reaching the end of the known
bytes, even if only a prefix of a future word is present. This test
allows every actual continuation since appended pairs cannot change
the bytes already pending.

There are 122,025 H, 2,824,437 K and 484 S states. The 10,809
first-dot matches spend two or three d. Continue S within the
remaining cell count, reserving three d on C and allowing repeated
dots. Taking the earliest depth for each queue and d leaves
14,518 entries.

| d spent before C | C entries | Remaining d |
|---:|---:|---:|
| 2 | 1,257 | 6 |
| 3 | 12,671 | 5 |
| 4 | 590 | 4 |

Group the entries by d and length. Use the [HKS32](HKS32.md)
finite automaton on each of the 19 groups and run
[synchronized reverse passes](ROUND_PRICE.md) on both pages. In the
[compiled check](hks24tail.cpp), every C step costs one, including
the terminal and every ASCII rotation. Each full pass therefore
costs at least one. With fixed endpoints keep paths undominated
in cost and d, with ties interchangeable. All low bytes of the
entries and spellings are at least 64, and only an identity rotation
can append a low byte. No group admits a C tail through 32 words.
Among the positive controls, entry 7D A7 A1 A4 does close on 22 in
15 words and three d, beginning with an ASCII rotation.

## At least four d through the first dot

At most four d remain on C. Reuse the complete
[reverse entry calculation](HKS32.md) through 256 bits. Charging
five bits to uppercase letters and eight to every other C scalar
admits every actual 32-word suffix. This gives 64 queues at three d
and 26,906 at four. The native suffix pair test keeps 4,241.
Reverse S, K and H as before, now allowing eight d overall and
a previous queue length of at most 24−n after undoing n cells.
The search visits 61,544 K and S states and 368,034 H states
without reaching a starter.

## Replay and search scope

After [setup](README.md), run
`PYTHONPATH=.deps:. python3 -B hks24.py`. The
[replay](out/replay-hks24.txt) records the two cases separately
and tests four exact C prices. Enable QR_HKS24 with QR_HKS32 for
the stronger guard. Keep the same 104 retained openings, no Byte
excess, 52-bit arrival on K before S, and no ASCII unless
[the full Byte residue test](ASCII104.md) puts all ASCII in C and
the combined word allowance is at most 32.
