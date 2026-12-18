# Exact lower bound after the first 368 bits

## Result

Prescribe the Unicode string, concatenated bytes and error-correction
level. Use the two reversible grammars from README.md. Let X and Y be
their minimum prices at the Model 2 version 1–9 count widths with count
overflow relaxed. Require a base spelling.

For **every X ≥ 969** the expanded price satisfies

    Y ≥ 8 ceil((X+8)/32) + 113.

Every step is sharp in this fixed-width model. The expression uses the
base optimizer's narrow-width price, even if a physical base symbol
requires wider headers. It is also a lower bound on the actual expanded
price at any version, since widths never decrease.

For a direct version test compare the bound with the level's capacities.
For example, a base price of 1,848 requires at least 577 bits. Level L
version 3 holds only 440. The example `cycle(58)` attains 577 in version 4
and its base fits version 9. That changes the grid from 53×53 to 33×33,
with the same text and bytes.

The coefficient 472 from the [previous theorem](BOUND352.md) extends
through X=1,004. For 941–960 the new tables require at least 361 bits,
for 961–968 at least 366, and for 969–1,004 at least 369. At X=1,016
the earlier affine expression would require 372. The explicit 369-bit
witness shows why that extrapolation fails. A simpler bound valid for
all X ≥ 267 is **4Y ≥ X+460**, with equality infinitely often in the
mathematical price model.

## More precise statement

For the ceiling Y ≤ t, the following maxima are simultaneous.

| Ceiling t | Maximum X | Maximum X−Y | Attaining Y |
|---|---:|---:|---:|
| 353–357 | 928 | 578 | 350 |
| 358–360 | 936 | 578 | 358 |
| 361–365 | 960 | 599 | 361 |
| 366–368 | 968 | 602 | 366 |
| t ≥ 369, n = floor((t−113)/8) | 32n−8 | 24n−121 | 8n+113 |

The lower bound is the inverse of the last line. For t ≥ 369 the
extremal expanded construction fits a physical version 1–9 exactly
when its price fits capacity. Discounting count overflow is harmless
for any price fitting those bands. Even version 9-L holds only 1,856
bits. The first overflowing count costs more than that in every mode.
For larger mathematical prices, the fixed-width construction proves an
arithmetic extremum only. A real symbol must be repriced at its own band.

## Bound for arbitrary lengths

Use the positive-interval search and global byte allocation of
[BOUND224.md](BOUND224.md). Preprocessing, alphabet and reverse pruning
are as in [BOUND352.md](BOUND352.md). Here are the three branches.

* A copyable plan can be copied with at most 12 extra bits per alternating
  group of at least 20 bits, so X−Y ≤ 3Y/5. The script checks the first
  eight ceilings and compares the slopes thereafter.
* For any incompatible implicit plan, `implicit_global.py` proves
  4Y−X ≥ 524 using a finite queue search and an additive byte weight.
  Its proof is independent of the unproved long-width hypotheses.
* For a declared incompatible plan, a violation at a long ceiling would
  force **4Y−X ≤ 487**. Indeed 4t−(32n−8) is at most 488 and
  3t−(24n−121) is at most 481. Keep only partial states with accumulated
  score at most 487. Omitted events and future transitions have
  nonnegative score.

The compiled search has no length or price limit in its `fold` mode.
Before 369 bits keep the exact accumulated price. From 369 on keep only
its residue modulo eight, a flag that the threshold was passed, and
the ordinary state fields. The objective at each key is the least score.
All subsequent transitions have the same options and increments at a
common key. They cannot cross back below the threshold. Thus discarding
a higher score at the same key is safe. New or improved entries are
propagated until the queue is empty, including transitions wrapping the
residue. This is a finite calculation. Growing the unmatched queue by
one byte costs at least 12 units of score, or at least 48 to grow it
by two. Zero-score steps cannot increase its length. The remaining
state fields are all finite, and every improvement is an integer
decrease. Zero-score cycles therefore require no arbitrary cutoff.

Both orientations together visit 1,090,314 states. All 16 surviving
terminal summaries are forward, aligned at both ends and in Byte mode
at each endpoint. They have score 460, 472 or 484. A reported price
for an interval past the threshold represents its residue. Every such
interval ends at residue 1. The only terminal prices with a different
residue are below 369, have score 472, and are at most 342.

For a putative counterexample at most 27 score remains. No new header,
neutral segment or additional native segment is affordable. Omitted
Byte data change the price by a multiple of eight. Thus an interval
ending at residue 1 still has total Y at residue 1. Since 4Y−X ≥ 460,
both maxima follow by rounding down to the preceding such price.
For a different residue only 15 score remains. An ASCII byte or even
one extra byte in a multibyte word costs 24 score. The only remaining
possibility is non-ASCII singletons on the terminal page. The first
page cannot supply them. They follow an alignment, so the whole suffix
can be copied using one base opening. Two or more such singletons save
another 24 in the upper allocation. At most one can matter, leaving Y
at most 350 and both quantities safely below the first long maxima.

For t between 353 and 368, the same argument needs the slightly higher
score ceiling 503 and only a finite price sweep to 368. All 29 terminal
summaries have score at least 472 with both endpoints aligned in Byte
mode. At most 31 score remains. Consequently only Byte continuations
matter. A charge of 24 for each extra raw byte beyond one per non-ASCII
scalar covers multibyte words and ASCII. The remaining cases with only
non-ASCII singletons receive the one-run suffix charge. The finite
enumeration in `staircase.small` checks both maxima for all sixteen
ceilings. The witnesses are listed in `midpoints.py`.

## Why the repeating examples attain equality

Take `cycle(n)` in cases.py with n=32+4k+r, 0 ≤ r < 4. The text is a
ten-scalar prefix, k copies of `ˇŠˇĐ`, and one of four tails. The raw
payload has exactly two more bytes than scalars, so the byte offset
can exceed the scalar index by at most two. At every repetition boundary
the next two bytes are B7 D0. The repeated four-byte block is B7 D0 B7 A9.

The initial Arabic letter and middle dot exclude both implicit base
paths. The declared check needs to examine only the prefix plus its
two lookahead bytes. The sole possible ending position is byte 10 with
assignment 12, Byte mode and least cost 296. Each repetition from that
state returns to the same assignment and mode, advances four bytes
and adds exactly 128 bits. No alternative offset survives. The four
tails exhaust the remaining bytes with total price 32n−8. This gives
an induction over every k, independent of the main optimizer.

The expanded spelling declares 26 for the first two bytes, 30 for the
dot in Hanzi mode, 6 for the Latin run and 22 for the Cyrillic run.
Its price is 8n+113. A lower price would contradict the previous ceiling's
base maximum. This proves equality, including the first step at n=32.

## Replay

Use README.md for setup. Run `python3 implicit_global.py`,
`python3 midpoints.py` and `python3 staircase.py`. The last builds the
compiled verifier locally, checks the price induction and both sweeps,
and regenerates the transition examples under `out/staircase`.
`python3 horizon.py` provides an extra direct Python exclusion at score
459 without any price coordinate. The exact-input results also admit
the broader paired-reader checks of PROJECTION.md.
