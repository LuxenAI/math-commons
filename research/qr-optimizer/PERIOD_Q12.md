# Two more sharp prices for a 7-Q to 4-Q reduction

Use the [paired Model 2 grammars](README.md) with the same Unicode text,
concatenated payload and level Q. The strict minimum version is 7 and
the expanded minimum version is 4. Let X and Y be their minimum
unpadded prices. Pick any expanded minimizer and sum length minus one
over its Byte scalars to obtain t. Competing plans of **all** counts
enter the minimization for a fixed input.

| t | Least Y | Example X | Y minus the [periodic minimum](PERIOD.md) |
|---:|---:|---:|---:|
| 11 | [345](out/period-q12/11-expanded.png) | [632](out/period-q12/11-strict.png) | 51 |
| 12 | [350](out/period-q12/12-expanded.png) | [616](out/period-q12/12-strict.png) | 48 |

Both examples shrink 45×45 to 33×33, saving 46.22% of the modules
before the quiet zone. These are synthetic inputs. Priority is
unverified. See [the preceding counts](PERIOD_Q.md) and
[counts 13 and 14](PERIOD_Q14.md).

## Normalized search

The capacities imply 608 < X ≤ 704 and 272 < Y ≤ 384.
As in [the earlier Q calculation](PERIOD_Q.md), copying would give
X ≤ 384+12·15 = 564 unless there is an incompatible Hanzi cell.
Through 349 bits [the implicit exclusion](ONSET.md) forces a declared
plan. Retain the positive interval in either orientation around the
exceptional dot A1 A4 on assignment 30, called S.

Write p for the retained price, k for its count, r = p−8k and u
for its part of the [strict Byte cover G](BOUND224.md). The normalized
score f = 4r−(u−8k) charges four per opening bit, 12 per native cell
and 24 per greedy join. Both r and f are nondecreasing. Omitted
material adds nonnegative score. The strict cover is a multiple of
eight, so G ≥ 616. Hence r ≤ Y−8t and f ≤ 4Y−616−24t.
One bit below each proposed minimum gives the joint search limits
r ≤ 256 and f ≤ 496. Apply the existing Q search with k ≤ 12 and
the following refinements.

## Inverting two assignments

The retained interval cannot start in the S segment of the dot.
There is no reversed S start. The only forward S starts leave B1
or AE, neither permitting an ASCII rotation or a second S cell.
Thus another opening precedes the marked segment in this interval.
At least one declaration follows the dot in scan order. Even with
only a 96-point first opening, S costs at least 112+12 and each
further declaration costs at least 96. Thus three further declarations
would cost at least 508. An optional unmarked Latin-1 ending in
reverse is allowed throughout.

The [one-assignment test](PERIOD_Q.md) reserves at least 80 forward
or 124 reverse beyond the last opening. A declaration before S in
addition to the current one requires at least 32+41+24+80 = 177
more normalized bits. Therefore on a multibyte page with at most
176 remaining we need consider only the current page followed by
S and one or two declarations. On S before the mark, leaving and
returning costs at least 96+112+12+96 = 316 more score units. Apply
the next test there only when that exceeds the remaining score.

Use the following reservations for two declarations after S.

| Queue position | Reserve | Maximum remaining bits for applying the test |
|---|---:|---:|
| Before S, on page 20, 26, 28 or 29 | 28+13+48 | 176 |
| On S before the dot | 13+48 | 148 |
| Immediately after the dot | 48 | 135 |

The remainder is at most 87. A direct exit would instead have at most
111 beyond its reservations. The direct forward lookup through 112
therefore suffices and the direct reverse lower bound excludes it.
Apply the direct test to the queue before the dot even when checking
the queue immediately after it.

For the two-declaration case [period_two.cpp](period_two.cpp) inverts
all suffixes through ten non-ASCII words. Waive extra mode headers
and charge eight per such word on either declared page. Start with
all terminal queues, including crossings, plus the optional reverse
83 for a final unmarked word. Track the possible last pages by a
mask. At any step prepend a word on a new page and then continue only
on that page. After this switch the mask records possible earlier
pages. The last layer includes a switch at the very last step.

For strict and expanded words x and y in scan order, a suffix queue q
admits the predecessor xq with a suffix y removed whenever that
predecessor is nonempty. Try both complete matches within q and
partial matches overlapping x. Invert free ASCII rotations throughout.
An uncatalogued UTF-8 identity must be a cyclic suffix of q. Permit
each length from two through four when the lead byte has that length,
relaxing the other bytes.

Prepend further S cells for 13 bits each. The reversed dot must
remain intact. Every reversed S word containing A4 is A4 BC EF
and cannot consume the A4 in A4 A1. Forward, no S word contains
A1 A4 and none starts with A4. Thus the pair must still occur or
its A4 must be first. Rotating a low byte cannot consume either
high mark. Immediately after the dot the queue ends with its two
bytes, since every possible strict dot word has length at most two
and cannot consume a first expanded dot byte by overlap. Keep
precisely this suffix condition at that point. Undo the dot, any
earlier S and, for the first row of the table, any number of words
on the current page. At fixed queue and phase keep the least cost.

The same two-declaration calculation also indexes continuations
starting on UTF-8 after S. When one declaration remains and at
most 87 body bits fit beyond its opening, try an immediate switch
using the existing fixed-page table. Otherwise at least one more
UTF-8 word is needed, so require membership in the new index.

| Orientation | Post-dot queues | Before S | Earlier on 26 | On 26 before last change |
|---|---:|---:|---:|---:|
| Forward | 431 | 1,320 | 1,861 | 117,413 |
| Reverse | 581 | 1,951 | 2,806 | 64,348 |

## Closing the summaries

The sweep visits 594,793 forward and 2,178,291 reverse states.
All 176 terminal summaries are forward, aligned at both ends, and
begin and end in Byte. Apply the [omitted-block calculation](PERIOD_H.md)
with separate flags for high Byte words only, at least one ASCII
Byte, or any non-Byte word. At each omitted cost i and extra count
j maximize the exterior cover within each flag.

Whenever the combined cover could exceed 608, the checker finds
Byte words only, a final singleton page, and at most 15 spare bits.
No new declaration fits. With fewer than 12 spare bits and no
ASCII, use the [interior rewrite](PERIOD_Q.md) on 29 and one more
minimality test. If the first Byte word on 29 immediately after S
also belongs to S, move it to S. Its body drops from 16 to 13 bits.
A vacated Byte header disappears. Its declaration can move to the
next segment if still necessary. The 113 common words have identical
scalar values. Either rewrite contradicts minimality, removing six
completions. The search keeps a separate flag for such opportunities
before comparing scores.

In the remaining 68 cases copy the aligned exterior directly.
The first assignment is 26, 28 or 29, which cannot supply a high
singleton. The last assignment and any extra unmarked Latin-1
prefix supply only singletons. There can be at most one additional
Byte header and it requires at least 12 spare bits. Thus the
prefix on the first assignment needs an opening only if j > 0,
and at least ceil(j/3) high words then belong to it. With h equal
to one if any ASCII Byte occurred and zero otherwise, there are
at most i/8−j−h high exterior words. Each remaining occupied
singleton side needs one such word. Charge i plus 24 per possible
opening. ASCII can always attach to the neighboring declared runs.
The first retained word grows the queue and cannot be U+FEFF.
The [UTF-8 boundary rule](BOUND224.md) still applies inside.

The largest surviving strict upper cost is 608 for **each** count.
That fits version 6-Q, proving both lower bounds.

Run `python3 period_q12.py` after [setup](README.md) and the linked
prerequisites. The [replay](out/replay-period-q12.txt) rebuilds all
tables and decodes the examples with both readers. Independent
[packing](cuts.py) and [projection](PROJECTION.md) bounds certify
the fixed-input optima.
