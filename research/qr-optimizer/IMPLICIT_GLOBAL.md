# Global bounds for incompatible implicit Hanzi

Use the single-symbol grammars in README.md and require a base spelling
of the same text and concatenated bytes. Let X be the optimal base price.
If an expanded spelling of price Y uses no declaration and contains
a Hanzi cell outside the strict base table, the following hold.

| Count widths for Y | Count widths for X | Bound | Replay |
|---|---|---|---|
| 1–9 | 1–9 | **4Y − X ≥ 524** | `python3 -B implicit_global.py` |
| 1–9 | 27–40 | **5Y − X ≥ 625** | `python3 -B implicit_global.py --mixed` |
| 10–26 | 27–40 | **5Y − X ≥ 751** | `python3 -B implicit_global.py --wide` |

The [bidirectional proof](V10_LOWER.md) strengthens the first row to 720.
There is no cutoff on Y. All three proofs allow extra guesses and work with
relaxed count limits. The last paragraph also handles Byte count splits.

## Lag

Write x and y for one scalar's base and expanded bytes. Fix any actual
base spelling. Native base units are available as declared Byte units
with the same raw bytes. All alternatives are in `mappings.alphabet()`.
An omitted scalar has only UTF-8. A non-strict cell has x unequal to y
and length difference at most one.

Cut at equal cumulative lengths. In either direction match a leading
stream with pending bytes q to the other stream by prefix cancellation.
If their next words are p and s, use `q+p=s+r`. ASCII rotates q when
possible. Reversal reverses both unit order and individual byte words.

* With implicit UTF-8 the base length can gain at most one per scalar.
  A positive base lead therefore starts at equality. A non-strict cell
  cannot jump across zero or align at both ends, so must occur in such
  a prefix in one direction. Omitted UTF-8 identities must be prefixes
  of q repeated forever. Unrestricted closure reaches 14 and 17
  residuals including the empty string, without encountering the cell.
* With Latin-1 or Shift JIS the expanded length can gain at most one.
  A negative lag could only return to zero via a longer y ending in x.
  The tables have no such pair. Thus the cell lies in an interval with
  a strictly positive expanded lead between its cuts.

## Charging a base spelling

For N payload bytes, allocate 8N bits plus J per declared Byte run,
where J includes a 12-bit declaration. Attach ASCII to neighboring
runs. Neither remaining branch admits U+FEFF. A run is feasible when
the compact assignment sets intersect. Taking the longest feasible
prefix minimizes run count, since a shorter prefix leaves a larger
suffix to cover. The number of saved starts is reversal invariant and
at least the sum of saved starts on disjoint subintervals.

| Quantity | Narrow | Middle / wide |
|---|---:|---:|
| Multiplier S on Y | 4 | 5 |
| J per Byte opening or saved start | 24 | 32 |
| Native charge C = 13S − 16 − J | 12 | 17 |
| Weight multiplier W | 3 | 4 |
| One required Hanzi header R | 64 | 90 |
| Each additional header, at least | 48 | 70 |
| Left and right search caps | 221, 237 | 314, 345 |

Deduct the cover from SY using `8 sum |y| = 8N` globally. Before saved
starts, a non-ASCII Byte word contributes `J(|y|−1)`, a native unit C,
and ASCII at least `3S−8` per scalar. Latin-1 additionally charges
each pair `W(w(x)−w(y))` using additive byte weights `envelope.LATIN`.
The adjustments sum to zero. The script checks that changed Latin-1
words have difference at least 2 and native words at least −3. Every
adjusted charge is nonnegative.

Retain the interval above. Drop ASCII costs and reserve R. Charge each
remaining mode change the minimum additional header. A violation
leaves at most 459, 544 or 660 for the adjusted units, mode changes and
saved starts. Take the first charged unit pushing this sum above the
left cap, or the last unit if it never does. Its preceding prefix fits
the left cap. Its following suffix fits the right cap by subtracting
at least the left cap plus one when such a suffix exists. Reversing
the suffix preserves its charge.

The script retains the cheapest state at each pending string, mode,
hit flag and current assignment intersection. It allows the dividing
unit for free and ignores both seam labels. Matching residuals in
reverse byte order is necessary. No join with a non-strict cell is
possible.

| Guess | Narrow forward | Narrow reverse | Middle forward | Middle reverse |
|---|---:|---:|---:|---:|
| Shift JIS | 30,319 | 3,332 | 30,319 | 5,100 |
| Latin-1 | 479,146 | 319,789 | 427,964 | 694,070 |

The mixed run uses the right column for S, J, C and W, with R = 80,
additional headers costing at least 60 and caps of 261 and 282.
Shift JIS reaches 5,401 forward and 1,731 reverse residuals, Latin-1
63,424 and 86,155.

## Byte count overflow

Let h count native cells, B Byte segments, t two-byte Byte units, a
changed singletons on the expanded side, g unchanged non-ASCII
singletons and L ASCII scalars. Let u count good adjacencies within
Byte segments after deleting ASCII. Then `g ≤ a+t+B+u` by counting
good runs. The unadjusted charge before count splits is at least
`R + 12SB + Ch + Jt + Ju + (3S−8)L`.

Latin-1 has t=0 and `2a ≤ 3h` by the byte weights. Shift JIS has
`2a ≤ h+t`, since the script checks each changed singleton costs at
least three base bytes and h+t counts all excess bytes over one per
scalar. Thus `N=2h+2t+a+g+L ≤ 5h+4t+B+u+L`, giving at least
`R+CN/5`. If M is the first Byte count overflow, splitting before it
at scalar boundaries costs at most `(J−12)N/(M−4)` in extra headers,
with the same assignment. For N ≥ M the remainder already exceeds
the target in all three cases.
