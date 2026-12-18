# A grid bound without synchronized readers

Under the conditions below, any candidate QR Model 2 symbol
retains at least **529/2601** of the base grid area. The saving
is at most **79.661669%** before the quiet zone. A verified
[40-L](out/aggregate/40-L.png) to [16-L](out/aggregate/16-L.png)
pair saves 79.057742%. This leaves less than 0.604 percentage
points between the example and the ceiling.

The bound covers changes of lead, characters straddling segment
boundaries in C++, and candidate words unavailable to the aligned
optimizer. The [earlier sharp ceiling](VERSIONS.md) of 79.057742%
compares two specified reversible grammars. Its proof does not
extend automatically to this wider class.

## Assumptions

* Use the [original base optimizer](README.md) with a feasible
  spelling of the fixed text on the prescribed bytes. Use its
  minimum version b. Compare a single valid candidate with the
  same correction level, Unicode text, and C++ payload bytes.
  Use clean text without U+FEFF or U+FFFD. Every scalar in the
  base spelling has a declared Byte spelling on its original
  bytes. This includes the strict Hanzi and Kanji words.
* Allow Numeric, Alphanumeric, Byte, Kanji, subset-1 Hanzi and
  ECI. No FNC1, structured append, empty segments, normalization
  or malformed data. Count unpadded bits, including headers.
* Numeric and Alphanumeric emit their literal ASCII characters
  and bytes. For the other modes require only the following
  **aggregate count**. If the candidate has B Byte bytes and K
  native cells, its text outside the packed segments contains
  at most B + K scalars. Its remaining raw payload has B + 2K
  bytes. No alignment of individual words is assumed.

The count follows for the [pinned readers](JOINT_FLOOR.md) on
well-formed segments. The JavaScript parser uses one two-byte
word per Kanji or Hanzi character. Its supported Byte decoders
return at most one scalar per input byte on average, including
the Big5 cases producing two scalars from a pair. C++ supplies
the payload bytes. One can alternatively check the two counts
directly on a candidate. The opt-in optimizer meets them by
construction, with one JS scalar per word.

## Charge the whole input at once

Let i be the base count-width band, j the candidate band and
Hₘ the mode header at the indicated width. Write
D = 12 + H₄(i), which is 24 or 32.

Take the candidate's Numeric and Alphanumeric segments at their
**text positions**. Copy them in the base spelling. Every ASCII
scalar there has the same one-byte spelling, even if the earlier
characters consumed different numbers of bytes. All other base
scalars can be issued as separate declared Byte segments. Charge
D bits per such scalar and eight per raw byte. Consecutive like
segments may merge. Packed modes carry the active assignment
through unchanged. The resulting upper bound X on the minimum
base price is

    X ≤ (D + 8)B + (D + 16)K
        + Σ packed segments (base header + packed payload).

The sum of the bytes assigned to the other base scalars equals
B + 2K because the copied ASCII characters consume exactly one
byte each. The assignment cost uses the bound B + K on their
number. This is why no comparison of the byte offsets inside
the stream is needed. Relaxed count widths suffice for a base
price test. Any stream fitting an actual capacity also fits
the corresponding count fields by [the count argument](README.md).

## From prices to versions

The [verifier](aggregate_bound.py) maximizes the right side of
the inequality for a candidate budget t. It permits every segment
order and drops all candidate declaration costs. On a new segment
pay the candidate header. Charge the base header only for a
packed mode. Increment the candidate cost by 8 per Byte byte or
13 per native cell and add D + 8 or D + 16 to the bound respectively.
For Numeric use cyclic increments 4, 3, 3 on both sides. For
Alphanumeric use 6, 5. Preserve the last phase when extending,
reset it on an opening and take the largest value through t.

An independent enumeration using complete segment lengths checks
the first 501 budgets in every width pair. The phase recurrence
checks through all 23,648 possible data bits. For every pair and
every t ≥ 44 through that limit the maximum in this relaxation is

    (D + 8) floor((t − H₄(j))/8).

The relaxation is attained by an abstract single Byte segment.
A real pair with that price may not exist. For example a small
budget can force both readers to use the same spelling.

For each smaller base version u < b the bound must strictly
exceed its capacity. Check the largest such u in each width
band. At candidate version w use its own band j and find the
smallest t passing all those strict tests. Reject w if this t
exceeds its capacity. The [160 outcomes](out/aggregate.csv)
give the following smallest area ratios.

| Level | Base version | Candidate floor | Minimum retained area |
|---|---:|---:|---:|
| L | 34 | 13 | 529/2601 |
| M | 34 | 13 | 529/2601 |
| Q | 34 | 13 | 529/2601 |
| H | 38 | 15 | 5929/28561 |

At 40-L the preceding capacity is 22,496 bits. A middle-width
candidate needs at least 20 + 8 × 563 = 4,524 bits. Version
15-L has only 4,184. The 563-character, 565-byte [construction](cases.py)
uses 22,504 base bits and 4,643 paired bits. This proves the
16-L version floor is exact in the wider model.

Run `PYTHONPATH=.deps:. python3 -B aggregate_bound.py` to
[replay](out/replay-aggregate.txt) the arithmetic and the two
readers on this pair. Across the [existing examples](out/versions.csv)
60 attain the new version floor, 91 are one version higher and
nine are two higher. The gap in the global ceiling remains open.
Historical priority is unverified.
