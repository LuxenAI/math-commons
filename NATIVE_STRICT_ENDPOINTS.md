# One long shift is necessary to save six versions without the dot

The [strict native grid](NATIVE_STRICT_GRID.md) leaves eight possible
six-version reductions. Every one requires **exactly one shift**. At
38-L to 32-L it must span at least 470 cells and 441 native mode runs.
At 38-M to 32-M it must span at least 363 cells and 335 mode runs.
Either comparison permits at most 29 cells outside that shift.

| Start | Destination | Shift cells | Shift mode runs | Outside cells at most | Sufficient cut sum |
|---|---|---:|---:|---:|---:|
| 31-L | 25-L | 315–393 | 291–325 | 33 | 21,617 |
| 32-L | 26-L | 321–441 | 297–351 | 73 | 26,164 |
| 38-L | 32-L | 470–558 | 441–479 | 29 | 20,698 |
| 39-L | 33-L | 483–613 | 455–509 | 69 | 24,301 |
| 40-L | 34-L | 477–695 | 449–541 | 159 | 32,469 |
| 38-M | 32-M | 363–453 | 335–373 | 29 | 20,659 |
| 39-M | 33-M | 377–489 | 349–395 | 53 | 22,806 |
| 40-M | 34-M | 390–528 | 361–421 | 79 | 25,178 |

The last column gives a target for future proofs by the
[moving cut](NATIVE_STRICT_MOVE.md). The verified sum is 17,780.
An input realizing any of these reductions remains unknown. For each
comparison keep the same text, raw bytes, error correction level and
declared two-reader contract on the 13,976 strict cells, in one
QR Model 2 symbol. No bound on intermediate lead is assumed.

## Two small endpoint checks

Use the full [trimmed strict transition table](NATIVE_STRICT.md). A
state retains the pending UTF-8 prefix, ordered queue, effective
assignment and native mode at the boundary. After the unique opener
on 15 start with ± queued. Follow every transition changing mode.
No terminal occurs among 398 states. Record all 317 distinct states
just after a first repeated mode.

From the empty terminal traverse backward, deleting the emitted suffix
and restoring the consumed scalar. Forbid any assignment change within
one mode. The search closes on 29 states. Their queue and prefix pairs
contain neither the opener residual nor any of the 317 exit residuals.
Thus every shift has a first repeated-mode edge, followed strictly
later by an assignment change within a mode. This proves **d ≥ 2 and
t ≥ 1** in the grid notation. In particular every strict shift must
split at least one native mode run across assignments.

## Retain the exact length correction

Use n cells, r maximal mode runs, d = n − r, e effective assignment
runs and t assignment changes within mode runs, h of them in Hanzi.
Let δ count Hanzi runs minus Kanji runs and o = 1 − δ. The
[fixed cut](NATIVE_STRICT_GRID.md) and [moving cut](NATIVE_STRICT_MOVE.md)
give for the isolated shift

    100(91d + 258e + 301t + 86h) + n − 1 ≥ 1,385,673
    100(91d + 301e + 401t + 100h) + n − 1 ≥ 1,808,973.

For the entire input replace e and n on the left by e − o and n − o.
Each Kanji endpoint forces a separate outside stretch contributing
at least one cell and declaration. All internal charges survive.
Thus the two integer thresholds are 13,857 and 18,090 minus
floor((n − o + 26)/100) in each case. Previously the deduction was
18 for every input.

As in the earlier grid use the least admissible r of the correct
parity at each d and δ. Increasing r by two costs at least 58 bits.
Each threshold then drops by at most one, so the required e can fall
by at most one and saves at most 12 bits for any fixed t and h.
This proves the minimum still occurs at the least r. Keeping the
length correction and endpoint checks raises 43 of the 172 price
floors by one to four bits. The number of feasible version comparisons
in this relaxation stays at 360. For example the 38-L floor rises
from 15,522 to 15,523 and the 39-M floor from 12,845 to 12,847.

For the sufficient cut sum, maximize the second left side at the
available destination capacity. Fix δ,d,t,h and take the largest
affordable e, dropping the first charge for a relaxation. Raising
r by two lowers the affordable e by at least four, so again only
the least r matters. A disjoint cut with unscaled sum S requires
that left side to reach 100 S + 30,973. The checker gives the first
integer S that would make this impossible.

## Bounding the unique shift

For the eight rows take x = capacity at the preceding version plus
one, y = destination capacity and b = 29 for middle or 31 for wide.
Use X ≥ x and Y ≤ y, with X the wide aligned price and Y the price
of the competing plan at the destination. The full charge
W = 91d + 301e + 401t + 100h satisfies

    W ≤ λ (43y − b x + 2(43 − b)),
    λ = 123/196 at middle widths and 7/12 at wide widths.

Indeed substituting the grid formulas cancels r. The parenthesis
bounds 13(43 − b)d + 43(12e + (b − 15)t + 4h) from above because
δ ≥ −1. Check the coefficients of d − t, t, e and h separately
after multiplying by λ. The largest resulting ceiling across the
eight rows is 32,853. Two shifts would require at least 36,144 since
their charges survive joins, and a version drop requires a shift.

Now use r,d,t,h,e on the shift alone, with odd r ≥ 3 and n = r + d.
Its ends are Hanzi and the closing pair includes a Kanji. Its prices
obey

    Xs = 43r + 2 + 13d
    Ys ≥ br + 2 + 13d + 12e + (b − 15)t + 4h.

Minimize the right side as above. For m nonempty aligned stretches
outside the shift, m = 1 or 2, let c be the number touching the shift
in Hanzi and g the number ending in Kanji at the far end. Write q for
their total mode runs and z for the remaining outside cells. The least
possible q is m + |m − c − g|. Indeed a stretch needs one run for
equal end modes and two otherwise. Pairing the endpoints to minimize
unequal pairs gives that formula. Any further runs come in pairs.
The price increments obey

    X − Xs = 43q + 13z − 30c − 2g
    Y − Ys ≥ (b + 12)q + 13z + 2c − 2g.

Each Hanzi contact saves 32 aligned bits. The competitor cannot
merge with the opener on 15 or the closer on 26. Each outside stretch
uses its aligned price as a lower bound. Also allow empty exterior
with both increments zero.

For each exterior budget maximize the first increment by scanning
q,c,g at z = 0 and adding 13 to both prices for each further cell.
Use this table to retain every shift length and run count able to
meet x and y. For the maximum exterior length instead take the largest
affordable z at each q,c,g. As q increases by two, q + z decreases.
The tests independently enumerate exterior lengths and endpoint
patterns, checking all range limits. They also invert both sides of
all 172 price boundaries.

## Replay

Run from the lab root with the [pinned dependencies](CORE_ORDER.md#replay)
after the linked charge checks. The first command rebuilds the strict
transition table. Neither command reruns a large charge search.

    PYTHONPATH=.deps:. python3 -B native_strict_endpoints.py
    PYTHONPATH=.deps:. python3 -B test_native_strict_endpoints.py
