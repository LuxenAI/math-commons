# Two marked bytes with known positions

For a forward [positive interval](NARROW_L.md) ending on ECI 22,
keeping the queue length and the position of each marked pair
can give a strictly larger lower bound. Here is a sharp example.
The first two queues are cyclic shifts with the **same wrapped
pair A1 EC** and the same multiset of internal adjacent pairs.
They require different numbers of remaining words.

| Incoming queue in hex | Earlier pair bound | Positional bound | Minimum d | Minimum words | Data bits |
|---|---:|---:|---:|---:|---:|
| EC A1 EC E8 A1 | 9 | **12** | 3 | 9 | 72 |
| EC E8 A1 EC A1 | 9 | **14** | 3 | 11 | 88 |
| A7 B3 A7 A3 | 5 | **13** | 4 | 9 | 72 |

Both bound columns use the score **m + d**. Here m counts non-ASCII
singleton words on 22. A strict word x contributes its length minus
one to d, with a discount of one for a native-eligible pair. For
each queue one path attains both individual minima. The score
alone proves the word minimum under the indicated d cap.
An independent full-queue search also proves the word minimum
without that cap. The bits count only the remaining Byte data.

These are local bounds, allowing the remaining text to vary without
restricting the history of the strict encoder. The queues give
different terminal problems. No whole-symbol size reduction or
historical priority is claimed by this comparison.

## Terminal language

Use the [paired-reader alphabet](README.md). Permit every individual
base spelling of the same scalar as the emitted singleton y. Allow
arbitrary changes of the strict assignment. Require a positive
lead until the terminal step, with no ASCII rotations. If all
initial bytes are high this last condition is automatic, since y
is always high and there can be no first ASCII step.

A forward step satisfies q+y=x+r. It consumes the first |x| bytes
of q and appends y, unless |x| exceeds the length n of q. In that
case x=q+y aligns and ends the interval. A strict crossing would
need a three-byte x whose second byte equals y. None of the 523
rules allows this. Each step costs one plus its d and never
increases the queue length.

## Projection and proof

Maintain two families of prices. The first tracks one marked
letter a at index i in a queue of length n. The second tracks
two letters a,b at consecutive cyclic indices i and (i+1) mod n,
including the last-to-first pair. In each step forget unmarked
letters and permit any rule compatible with the marks. Every
true step is among the permitted moves.

* A mark not consumed moves left by |x| positions.
* Each consumed mark moves to the appended y in the last position
  of r. Two consumed marks therefore merge.
* If just the first of an internal pair is consumed, the result
  is a wrapped pair. Consuming only the front byte of a wrapped
  pair gives an internal pair. In either case the marks remain
  cyclic neighbours.
* At alignment no further charge is needed.

Compute the shortest distances to alignment for these projections.
At each n the rules of length two or three use only smaller lengths
or alignment. A unary rule preserves n, so a reverse shortest-path
search finishes the layer. The table covers 1 through 15 bytes.
Larger queues skip this optimization. The finite sentinel 30,000
may lower an unreachable price, which is safe.

The [checker](position.py) separately follows every forward
projection and tests the inequality

    price before ≤ 1 + d of this rule + price after.

For an untouched mark or pair only the cheapest step of a given
length is needed. The checker tests all choices of the unknown
marked bytes. With one or more marks consumed it tests each
compatible rule separately, including the alignment condition.
Summing these inequalities along a true completion proves every
initial price is a lower bound. Take the maximum over all cyclic
pairs, or the single price at length one. The traversal checks
this against the remaining m and d allowances when no further
header can be opened.

## Replay

After setup run `python3 position.py` with assertions enabled.
The [log](out/replay-position.txt) records 19,077,216 inequalities,
three sharp witnesses and 77 actual suffix states from the four
[earlier examples](QUEUE_PRICES.md). The new price exceeds
[the position-free pair bound](PAIR_L.md) on 43 of those states
and matches the actual suffix score on five.

For the three local witnesses, run [the exact queue search](queue_prices.py)
first minimizing d and then m, and again in the opposite order.
There are finitely many full queues since length never increases.
Taking the first extracted alignment minimizes the requested
lexicographic cost. Replaying the chosen strict words also checks
that their concatenation equals the incoming queue followed by
the emitted bytes. The C++ traversal flag is `-DQR_POSITION`.

In the tight L659 traversal, applying the position bound on
[rows 148–151](out/replay-position-L659.txt) leaves respectively
379,915,925, 70,619,597, 1,416,954 and 27,314 forward visits.
All reverse runs close immediately. Row 148 previously needed
1,835,469,126 visits. Each run rechecked the exact Byte counts
on that row. These visit totals predate the [H K S C test](HKS32.md).
