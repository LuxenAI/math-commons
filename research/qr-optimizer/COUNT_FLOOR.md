# A whole-symbol lower bound with arbitrary reader positions

Take any successful [paired declared plan](paired.py) and let Y be
its unpadded price. Let X be the optimum of the previous expanded
optimizer on exactly the same Unicode text and raw bytes. Allow
**arbitrary changes of lead**, including C++ characters spanning
multiple JS words or segments. Require an aligned declared spelling
of each JS word. In this optimizer that removes the twelve Hanzi
spellings available only in implicit mode. All five data modes and
all [paired reader rules](PAIRED.md) otherwise apply.

If X uses wide count widths, **Y ≥ (299/1003)X** even before
charging declarations and segment margins. More generally let i,j
be the widths for X,Y in the usual order 1–9, 10–26, 27–40.
Put A = 299, B = (905,959,1003)ᵢ. With E actual declarations,

    B(Y − 12E) ≥ A X + Σ m(mode),

summing the positive margins below once per paired data segment.
This is a finite inequality. No repeated period, intermediate
alignment or input size assumption is needed. Use fixed widths
relaxing count overflow as in [the optimizer](README.md). No claim
of sharpness or historical priority is made.

| Input | X wide | Y | Segments | E | Bound for these counts |
|---|---:|---:|---:|---:|---:|
| [Four, 14 copies](LEAD_FOUR.md) | 23,169 | 13,869 | 221 | 158 | 10,847 |
| [Two, 34 copies](PULSE_EXIT.md) | 21,696 | 10,174 | 124 | 122 | 8,880 |
| [All modes, 36 copies](ALL_MODES.md) | 23,134 | 10,960 | 131 | 127 | 9,429 |

These rows condition on the displayed plans' counts. A different
plan may use different counts. The fixed-input searches in the
links separately prove the actual minima. Reproduce the table and
all constants with `PYTHONPATH=.deps:. python3 -B count_floor.py`.
See [the checker](count_floor.py) and [replay](out/replay-count-floor.txt).

## A charge that cancels over the whole text

Give each Unicode scalar c an integer f(c) in [−11,0]. Set f = 0
on ASCII and ·. On other characters begin at −11, except 疯 and
锋 at −9. For each ordinary Hanzi c decoding as d on assignment 30,
raise f(c) to at least f(d) + 1 unless c is shared, in which case
require f(c) ≥ f(d). The checker constructs and verifies this
table, including the range. The two exceptional initial values
ensure the UTF-8 inequality below.

At each JS word charge δ equal to the sum of f for all C++ scalars
**ending** within its raw bytes, minus f for the JS scalar.
Always δ ≤ 11. Across the entire string Σδ = 0 since the outputs
agree. This does not require the boundaries of the two readings to
coincide.

A JS supplementary scalar requires its four-byte UTF-8 spelling on
26. Those bytes also make the identical C++ scalar, since a UTF-8
lead byte cannot belong to a preceding scalar. Equality of total
supplementary counts therefore prohibits all other supplementary
outputs. In particular C++ uses neither a surrogate pair on 25 nor
any other four-byte UTF-8 word on 26.

## Pairing neighboring Hanzi

Within a paired Hanzi segment, the aligned copy uses two labels.
Use 30 for · and 29 for other characters. When the paired assignment
is 30, also use 30 for every shared Hanzi. A cell labelled 30 always
has δ ≤ 0. Match adjacent 30→29 boundaries, except on assignment
26 where we match 29→30. Each such pair has **δ sum ≤ −1**.

* On 30 the height inequalities give this directly. On 28, 29 and
  30 all JS words finish at C++ boundaries. Every native cell starts
  high and must decode as two bytes or fail. Valid Byte and packed
  words decode directly. On 28, 29 and the single-byte assignments
  the checker simply adds the largest ordinary charge to that of ·.
* On 20 the dot bytes A1 A4 give two halfwidth scalars when aligned.
  If the first completes a Shift JIS pair its charge is at most −2
  and A4 still contributes −11. Either case pays for the worst
  following cell.
* On 25 an aligned dot followed by ordinary Hanzi has total charge
  at most −11. At odd offset the dot ends a scalar with low byte
  A1, of charge at most −8. The next cell ends a scalar with high
  byte A4, of charge −11 before subtracting the JS value.
* On 26 the two continuation bytes A1 A4 must finish a three-byte
  scalar. When an ordinary Hanzi precedes the dot it therefore
  completes one C++ scalar on its first byte, then starts the
  dot-ending scalar on its second. The checker maximizes f over
  all possible first completions with the given last byte, and
  checks every compatible ordinary word. The largest pair sum is −1.

## Turning pairs into bits

Write Hₖ(m) for the QR header at width k and C = 12 + Hᵢ(13).
Let s = 13(B−A), t = 1 for narrow i and zero otherwise, and

    p = (2C − t)A − 2s > 0,     s − tA = 11p.

For each segment charge the aligned copy at most one declaration
and header per run of its label. On a one-cell Hanzi run labelled
29 use Byte on 29 at narrow widths, saving one bit. These are valid
spellings on the same raw data. Adjacent identical pieces can merge.

If there are k matched pairs, the switch count is 2k + ε with
ε in {−1,0,1}. Every pair uses a distinct 29 run. A matched run
that misses the singleton saving contains at least one unmatched
29 cell. Use at most tA of that cell's slack to pay for the missing
saving. Thus each pair pays 2s − (2C−t)A = −p, at least p times
its charge. Each unmatched cell still pays at least 11p. When
ε = 1 there must be an unmatched 30 cell. It owes no singleton
saving and has nonpositive charge, so its full s can help pay
the extra switch. Including the initial run, the remaining margin
beyond pΣδ is at least

    m(13) = B Hⱼ(13) − A C + min(0, s − A C).

## Remaining modes

Copy Kanji on 20 and Byte on the paired assignment, mapping an
initial undeclared ASCII run to 3. Copy the two packed modes
directly. Conservatively allow an opening and declaration for each
segment. Define m(l) = B Hⱼ(l) − A(12 + Hᵢ(l)) + u(l), where

    u(8) = s − 11p
    u(1) = 3(B−A)
    u(2) = 5(B−A)
    u(4) = min(8(B−A) − 9p, 16(B−A) − 11p).

Kanji uses the universal charge bound. Packed symbols are ASCII,
with nonpositive charge, and their common body prices start at
three and five bits per character. A Byte word of length at least
two always pays for charge 11. Single-byte words normally contribute
zero charge. The only possible positive exception is a halfwidth
Shift JIS byte completing an earlier pair. Its charge is at most
9 and it leaves the decoder aligned, so it occurs at most once
per Byte segment. ASCII always has nonpositive charge. The checker
confirms each non-UTF-8 Byte spelling when aligned.

Adding the inequalities cancels pΣδ. The actual aligned optimum
can only improve on this copy. The checker verifies all positive
margins at every pair of widths.
