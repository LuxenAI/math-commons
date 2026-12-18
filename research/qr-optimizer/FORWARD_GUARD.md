# Two forward endpoint checks at version 10-M

Use the [paired-reader comparison](README.md) with the base requiring
version 10-M. At an expanded price below 554, suppose the forward
[positive interval](PRESSURE.md) contains **all 104 opening bits**
and ends on a declared single-byte page C. ASCII is allowed.

Both checks apply only to flag 1 in the refined traversal. At 104
this flag comes from the full J = 104 group in
[additional.py](additional.py). Every omitted-header alternative
has a different flag. Dominance preserves the opening count, native
count h and Byte counts b,t. The search separates caches by initial
assignment in this pass. At the first step on C with all openings
spent, no new native cell can follow in the interval.

## UTF-8 at the first opening

Use U for UTF-8, G for ordinary Hanzi on 29 and S for shared Hanzi
on 30. A first opening on 26 and last one on C force **U S G C**
or **U G S C**. The checker enumerates changes of the actual
assignment and mode, allowing every catalogued label inside. It
finds the two orders on each of 19 final pages. Each costs
24 + 28 + 28 + 24 bits.

Every expanded non-ASCII byte in either order is high. The pending
bytes at the first positive cut are high too. No first ASCII step
can rotate such a queue. Hence no ASCII separates the retained
high groups. Full headers force any omitted high words to belong
to U or C. ASCII in those endpoint runs, and ASCII-only segments
outside the runs, are permitted by the
[554-bit theorem](FORWARD_M.md). Apply that theorem to the entire
input, with its aligned ends included. It rules out either order
at the stated prices. This argument does not exclude a C group
followed by a terminal on another assignment.

## Ordinary Hanzi with zero Byte excess

With the first retained page 29 and t = 0, its label must be
ordinary Hanzi. Any omitted native cells are in this initial
segment. The [aligned-end argument](ENDPOINTS.md#omitted-words-from-aligned-ends)
continues to hold with exterior ASCII.

At a first departure in ordinary Hanzi a base lead can only leave
82. Neither another Hanzi cell nor ASCII can consume it. An
expanded lead can leave A6, AE or B1. Inverting all steps from
alignment gives only D1 and E4 as possible nonempty leads.
An inverse ASCII rotation would need a low last byte. A native
step changes the lead by at most one and cannot skip zero.
Consequently every omitted initial Hanzi cell aligns and its
base mask contains 29. Preceding ASCII spells identically and
does not change this argument.

With n native cells retained, these h−n omitted cells save at least
max(0,h−n−1) openings in a Byte cover. The greedy savings v on
the retained prefix add to this lower bound, since the two covers
may be concatenated. ASCII is available on every base Byte page.
For a total allowance u, reject whenever

    h − n > u − v + 1.

This test needs no savings from the trailing singleton group. It
also respects cache dominance, since a smaller v only relaxes it.

## Checks

Run `python3 forward_guard.py` after the
[forward family replay](FORWARD_M.md). It rechecks the labels and
Hanzi closures, exercises the C++ guard and verifies the attained
554-bit example with both readers. See the
[log](out/replay-forward-guard.txt).

Set the flag QR_FORWARD_M to the tested price. The build requires
the M thresholds 1,457 and 1,728 and a price below 554. For example,
run `python3 expanded_prices.py --case M 547 --tight --rows 304 325`.
All 22 patterns pass in both directions. Selected forward visit counts
are shown below. This is a partial range of the full exclusion.

| Pattern | Permitted ASCII | Forward visits |
|---:|---:|---:|
| 304 | 0 | 4,400,701 |
| 308 | 1 | 724,586 |
| 312 | 2 | 2,187,381 |
| 315 | 0 | 1,909,363 |
| 320 | 1 | 6,613,909 |
| 321 | 1 | 2,530,703 |
