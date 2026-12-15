# Smaller price intervals at version 10

Let the text, raw bytes and error correction be fixed within each
comparison. Use the base and expanded grammars of README.md. Take
the minimum across inputs with base minimum version 10 at the given
level. The following bounds count unpadded data bits.

| Level | Previous lower bound | New lower bound | Verified upper bound |
|---|---:|---:|---:|
| M | 513 | **525** | 554 |
| Q | 411 | **423** | 463 |

Both minimum versions were already known to be 5. The bit intervals
are narrower. See [the examples](VER10.md) for the upper bounds.

For the H case see [the endpoint proof](NARROW_HIGH.md).

## Widths and available slack

Use the notation of [NARROW_L.md](NARROW_L.md). At M we have X ≥ 1457
and Z ≤ 1728. At Q we have X ≥ 1057 and Z ≤ 1232. These bounds follow
from the capacities at versions 9 and 10. At the proposed ceilings
524 and 422 respectively, the copyable estimate X ≤ 8Y/5 and the
implicit incompatible estimate 4Y−X ≥ 704 are both impossible.
The [pressure bound](PRESSURE.md) handles smaller prices through
512 and 410 respectively.

For each remaining Y take x equal to the lower limit on X and z equal
to the upper limit on Z. The maximum spare score beyond the necessary
positive interval is

    50Y − 11 × 8 ceil(x/8) − 6(4x−3z) − 5642.

This reaches 590 at M and 562 at Q. Neither can pay for even the
cheapest omitted header, which costs 600. Thus every segment occurs
in the interval and there are no neutral segments. The same arithmetic
identities as at L apply. There are 2,408 profiles at M and 2,099 at Q.
All have b > t, so at least one non-ASCII Byte scalar uses one byte.

## Counting the headers

Let m count expanded data segments, r the declarations and F the
number of Hanzi segments. Then

    J = 12(m+r) + 4F,    m ≥ r ≥ 3,    F ≥ 1.

There is an initial declared group, the shared Hanzi group S
containing the exceptional dot, and a subsequent declared group.
Even in reverse, an unmarked Latin-1 ending cannot replace the last
declaration. Adjacent pieces of the same explicit mode and assignment
can merge. Each declared group thus contains at most one Hanzi
segment unless two are separated by Byte in the same group.

* For J = 76 we have m = r = 3 and F = 1. The first group must
  be Byte. Its non-ASCII words are multibyte by the catalogue. The
  singleton therefore forces the exit to be Byte, even if it is
  Shift JIS. All native cells are in S.
* At 84 the three segments would all have to be Hanzi. At 96 there
  must be three Hanzi among four segments with three declarations.
  All three declared groups must contain Hanzi. The extra segment
  can be Byte on 29, which cannot supply a non-ASCII singleton.
  An unmarked Latin-1 ending would require reverse order, whose
  start must be Byte on 26. Neither header total works.
* At 88 and 100 only one Hanzi segment is possible. Four Hanzi
  among four segments with three declarations would require a
  repeated identical explicit label. Thus the start must be Byte
  and t must be positive.

The halfwidth-kana run argument of NARROW_L.md gives a sufficient
test for a declared single-byte page C. In particular it is forced
if b exceeds 2t+d+u plus one at J ≤ 84, or plus floor((J−28)/12)+4
otherwise. When the test fails we keep all possible pages.

## Searches

Use the same queue equation, assignment intersections, two-mark
bounds and dominance checks as the L replay. The only different
constants in the compiled search are the Byte prefix limits.

* At J = 76, and at J = 88 when C is forced, all native cells are
  in S. At J = 76 with C forced at most b−ceil(t/3) singleton words
  can follow the dot because one initial Byte word contributes at
  most three excess bytes. Apply [the two-mark lemma](PAIR_L.md).
  The surviving cases require at least four S cells and t+u ≤ 11
  forward or 9 in reverse. With four-byte lookahead, `ByteStart`
  finds no marked S of length four or more.
* When C is forced and J is 80 or 92, apply `GBStart`. The final
  segment has b−t words. Its required cost is at least 292 on the
  two-mark scale. All the other bounds on omitted words and Kanji
  use the current x in place of 1857.
* `Tight` handles the other cases in both orientations. At least
  one native cell is present even when the estimate based on omitted
  openings alone would permit zero. The absence of a proof requiring
  C never restricts this enumeration to any particular final page.

Run `python3 narrow_more.py` after the pressure and mapping checks in
README.md. It checks the two-mark inequalities, regenerates the
catalogue, compiles the shorter-prefix variant, then verifies every
parameter set. All conclusions concern the stated encoder classes.

The combined replay used 49 GB tests and 60 full-interval patterns
at M, then 20 GB tests and 195 full-interval patterns at Q. The
longest marked S reached by the Byte prefix test was three cells
in each direction. No full-interval or GB test found a terminal.
