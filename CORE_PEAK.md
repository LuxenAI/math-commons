# A sharp 16-bit penalty beyond 64 scalars at peak lead two

Take a standalone core in the [declared clean BMP model](CORE.md).
Require an entire ECI 20 block consisting of `81 61` with C++ exactly
one completed scalar ahead of JS. The block reads as ∥ in JS and ‖ in
C++. Require the **maximum completed lead to equal two**. The prices
below minimize over all text and raw bytes meeting those conditions.

| Length condition | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---:|---:|---:|
| Any length | 1,883 | 1,994 | 2,072 |
| At least 65 scalars | 1,899 | 2,010 | 2,088 |

No length limit is imposed in either row. Each entry is an exact
unpadded bit minimum. A 64-scalar core attains the first row. Adding
one character attains the second, so increasing the minimum length
by one costs exactly **16 bits**. The [earlier result](CORE_RATES.md)
fixed the length at 64. The present comparison leaves open what happens
at larger peaks beyond that length.

## One extra character

In the [middle-width witness](out/core-peak/64-band1.txt) insert 襍
at zero-based position 55, immediately before the existing 襍. Append
`E8 B5` to the preceding Shift JIS Byte segment on 20. At that boundary
C++ is one scalar ahead, with 襍 waiting for JS. The inserted word reads
as 襍 on both sides and leaves the same queue and assignment. The two
octets cost 16 bits with no new header. The [65-scalar result](out/core-peak/65-band1.txt)
has the same peak lead. The narrow-width witness uses a different
spelling of ′ elsewhere, with the same insertion.

Both length classes have the same minimum versions. Each image below
uses the middle-width witness for its row of the first table.

| Level | Previous capacity | 64 scalars | 65 scalars | Capacity |
|---|---:|---|---|---:|
| L | 1,856 | [10-L](out/core-peak/64-10-L.png) | [10-L](out/core-peak/65-10-L.png) | 2,192 |
| M | 1,728 | [11-M](out/core-peak/64-11-M.png) | [11-M](out/core-peak/65-11-M.png) | 2,032 |
| Q | 1,952 | [14-Q](out/core-peak/64-14-Q.png) | [14-Q](out/core-peak/65-14-Q.png) | 2,088 |
| H | 1,784 | [16-H](out/core-peak/64-16-H.png) | [16-H](out/core-peak/65-16-H.png) | 2,024 |

## Which side can reach two?

Use the ordered word transitions and assignment and mode charges of
[CORE_BITS.md](CORE_BITS.md). A core is split into the approach
including the first ”, the isolated event and the suffix starting with
the singleton ‖. Both cuts require declarations. Restore all self-loops
because a longer visit can matter, including aligned copies at a
singleton and rotations of two equal letters. Preserve the full queue
and unfinished prefix. Each search records a flag indicating whether its
half has reached lead two. Join equal decoder states when either flag
is set.

| Widths | Approach A | Event | Suffix S reaching two | Unrestricted suffix |
|---|---:|---:|---:|---:|
| 1–9 | 188 | 37 | 1,658 | 1,292 |
| 10–26 | 194 | 39 | 1,761 | 1,384 |
| 27–40 | 200 | 41 | 1,831 | 1,444 |

The [checker](core_peak.py) first leaves lead unrestricted. From the
initial ” through the pending singleton ∥, all arrivals costing less
than A + 16 have eight approach words and cost at least A. The search
keeps a count capped at nine, so the absence of a count of nine excludes
every longer approach in this price range.

Moreover, any approach that reaches lead two costs **at least 700 bits**,
even if the lead can grow beyond two. Search from the two ends through
320 and 426 bits at narrow widths, or 320 and 434 bits at either other
width. No flagged states meet. Adding the unrestricted suffix lower
bounds from CORE_BITS.md and the event charge already exceeds the second
row of the first table in each case. Thus any cheaper candidate reaching
two must do so in its suffix. This last restriction also holds at
larger peaks.

## Suffix search with lengths

Now cap the lead at two and require the flag in the suffix. Begin the
reverse search with the mandatory triple ending in 比亥, charging three
words and the appropriate headers. Include the first and last open
assignment and mode when computing the price at a meeting.

| Widths | Forward limit | Reverse limit | Largest isolated word |
|---|---:|---:|---:|
| 1–9 | 830 | 890 | 48 |
| 10–26 | 882 | 949 | 56 |
| 27–40 | 919 | 982 | 56 |

For a target G, the two limits sum to G + W − 2 with W the largest
isolated word charge. Here G = S + 16, and G = 700 for the earlier
approach test. Any price below G has a cut inside both budgets. Take
the last forward prefix within budget. If the next step would cross
it, that step's price increase plus the merge saving at the cut is at
most W. The remaining standalone price is therefore at most
G − 2 + W minus the forward limit. If there is no crossing before
the fixed closing words, the reverse limit covers those words directly.

For identical decoder state, flag and adjacent label, settle visits in
increasing price order. At equal price keep the largest scalar count.
A costlier visit needs a strictly larger count to matter. Two other
tests bound the number of retained counts.

* At the same state, flag and label, discard visits at least 16 bits
  above the first price.
* At the same decoder state and flag, a cheaper label can lose at most
  12 plus the current label's header in a future merge. Discard a visit
  if even after this allowance a saving of at least 16 remains.

First consider the minimum without a length restriction. Neither test
can discard a necessary visit on a cheapest path, since a strictly
cheaper replacement preserves the flag and all future possibilities.
The least joined price is S. This proves the unrestricted-length
minimum for the suffix in the searched graph. Now consider a path of
price below S + 16. Any replacement saving at least 16 would contradict
that first minimum, irrespective of its length. So both tests remain
valid. Equal-price visits and cheaper visits retaining at least as many
words preserve the lower constraint on length.

No retained meeting below S + 16 reaches 56 suffix words. For a total
of at least 65, either the approach has at least nine words or the
suffix has at least 56, since the event uses one. The respective
bounds A + 16 or S + 16 establish the second row.

## Replay

From the project root use the [pinned environment](CORE_ORDER.md#replay).
The unrestricted suffix floors are verified separately by
`python3 -B core_bits.py`. Run the new calculation with

```sh
PYTHONPATH=.deps:. python3 -B core_peak.py
```

The [recorded run](out/replay-core-peak.txt) lists the prices, retained
visits, joins and image checks. For each witness the script checks every
JS word, the complete JS segments, C++ block decoding and the lead at
every word boundary. Both pinned readers verify all rendered symbols.
Narrow prices exceed 9-L capacity, so those witnesses are serialized at
the narrow widths for pricing and rendered at 10-L for decoding.
Historical priority is unverified.
