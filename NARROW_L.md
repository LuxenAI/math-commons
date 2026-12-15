# Version 10-L requires at least 630 expanded bits

Fix one nonempty text and payload under the comparison rules in
README.md. If the smallest base symbol at level L is version 10, its
narrow expanded price is **at least 630 bits**. Version 4-L holds 640.
The smallest achievable version for this cell is still either 4 or 5.

Use [PRESSURE.md](PRESSURE.md), including its notation and its search
on the positive interval of a declared incompatible dot. The other
two branches already exceed 629. Take an optimal narrow expanded
spelling and suppose 626 ≤ Y ≤ 629. The smaller prices have already
been excluded. We have X ≥ 1,857, Z ≤ 2,192, G ≥ 1,864 and
4X−3Z ≥ 852. Here G is the greedy Byte cover of the base spelling
that minimizes Z.

## Charging the part outside the search

The interval search alone forces at least 5,642 points. The entire
available score, 50Y−11G−6(4X−3Z), is at most 50Y−11×1864−6×852.
That leaves at most **192** points, even at 629.

Every ASCII Byte scalar would cost 50×8−166 = 234 points. A Numeric
or Alphanumeric segment needs an omitted header worth at least 650,
even though its data contribution may be small. Every other omitted
data header or declaration costs at least 600. No such event is
possible. There are no ASCII scalars, and every segment header is
charged inside the interval. This allows untouched words at the
beginning of its first segment and end of its last. Any additional
greedy join outside the interval would cost 264. In particular, a
separate run of two unchanged same-page words outside is impossible.
These comparisons use disjoint covers as in BRIDGE.md.

## Arithmetic profiles

Let h be the number of native cells, n the total bytes in Byte mode,
t the excess of n over the number b of Byte scalars, and u the saved
base openings. Let d = h+t−U, with U the base native-eligible count.
For the total header and declaration price J the exact identities are

    Y = J + 13h + 8n
    G = 32n + 40h − 24(t+u)
    p = 8(2h+n) + 15(h+t−d) ≥ 4X−3Z ≥ 852
    f = 50Y − 11G − 6p = 50J + 24h + 174t + 264u + 90d ≥ 5642.

All retained interval points are included in f. This last assertion
uses the proof of PRESSURE.md with the actual base words, before
bounding G and p by prices. This is why at most floor((f−5642)/24)
native cells may be omitted.

For clarity use **S** for the shared Hanzi segment under ECI 30. In the
positive orientation a Byte start uses 26, 28 or 29, always with a
multibyte word. A native start uses ordinary Hanzi under 29 or S itself.
In reverse only 26 can start. The two starts in S have residuals AE and
B1. Neither admits another S word. A dot therefore needs an earlier
group costing at least 24, its own 28, and a later group costing at
least 24. The sole reverse Latin-1 exception needs an intervening page
by BOUND352.md. Hence J ≥ 76 and is a multiple of four. The catalogue
assertions in narrow_l.py check the starts and the failure to continue S.

Enumerating the integer constraints in `profiles()` leaves 4, 10, 19
and 44 profiles at the four successive prices. The largest J is 100.

## Which segments can occur?

Some Byte segment must use a declared single-byte assignment C
(3–13, 15–18 or 21–24). Otherwise all singletons come from Shift JIS or
an unmarked Latin-1 prefix. In reverse the latter can only close on
residual 83 and cannot extend backward through an earlier Latin-1 step.
Only one more unchanged singleton can follow alignment, so this
exception supplies at most two.

Each Shift JIS singleton is halfwidth kana. The base word is either
identical or a three-byte UTF-8 word costing two units of d. In the
Shift JIS Byte segments the number of identical words is at most the
changed ones plus the multibyte words plus the number of such segments
plus u. This follows by counting contiguous runs of identical spellings
on that page. Thus b ≤ 2t+d+u+floor((J−28)/12)+2, including all
multibyte Byte scalars. Every surviving profile violates this inequality.

The initial page, S and C are distinct. A start in S would need another
page before returning to S, costing at least 28+24+28+24. With a
24-bit Byte start, the three required groups cost 76. With an ordinary
Hanzi start they cost 80. Another declared page costs at least 24.
Here are all remaining possibilities.

* J = 76 or 88 allows a leading Byte segment, S, and C. At 88 a
  reversed unmarked Latin-1 ending or an extra Byte header can occur.
  A change between ordinary Hanzi and Byte on 29 would instead cost
  40 in total for the two, giving J = 92.
* J = 80 or 92 allows ordinary Hanzi on 29, S and C. At 92 the first
  page also has a Byte segment under 29, in either order. The reverse
  orientation cannot start with 29. The first case has t = 0 and the
  second requires t > 0.
* J = 84 and 96 have no such decomposition. At 100 all arithmetic
  profiles have t = 0, excluding a Byte start. The 20 bits remaining
  after an ordinary Hanzi start, S and C cannot be spent.

Adjacent pieces with identical explicit labels can be merged, saving
a header, so an optimum has no such split. The unmarked segment can
occur only in reverse here since it cannot start the positive interval.
All intervening modes must be charged in the interval.

## Exhausting the two patterns

For J = 76 or 88 every native cell is in S. We need 13 ≤ h ≤ 29 and
t+u ≤ 8. `ByteStart` enumerates the initial mismatching Byte words
and every compatible continuation to S, allowing both types of start
and both orientations. The retained S segment has to be complete
because it is between the other groups. Additional UTF-8 identities
are allowed by periodic extension of the queue. The largest marked S
lengths reached are three forward and five in reverse. No assumption
on the final Byte group is needed.

For J = 80 or 92 all words before C are two bytes. They are under 29
then 30. There are no halfwidth kana. Any eligible base Kanji has only
assignment 20 for its bytes. Each such greedy group can be changed
to native Kanji, saving three bits per cell. Hence their number is at
most floor((G−1857)/3). A forward terminal needs d ≥ 1, as checked by
the catalogue. These conditions leave five tests.

`GBStart` enumerates the initial residuals from 29. The expanded lead
can grow by just one per step, so the interval starts aligned. Keep
ordinary Hanzi and all non-strict GB2312 Byte options. For a strict
word in Byte mode the same pair in native mode is included for free
in the t counter. Ignore the order of these modes and cap the number
of pairs by h+t. Upon seeing the dot and reaching the minimum number
of retained pairs, try each final C. Of the b Byte words, t are pairs under 29 and b−t
are singletons on C. The remaining expanded words
are singletons, so a crossing to a negative lag could never recover.
After alignment all remaining words must be identical on that page.
This allows at most one omitted terminal singleton. The search checks
both permitted lengths, allowing the original caps on u, d and Kanji
even on a shorter subinterval. No terminal survives.

Run `python3 bridge.py` for the score certificate and
`python3 narrow_l.py` for these cases. The latter regenerates the
transitions and compiles the independent, bounded C++ traversal. The
result is a lower bound across inputs. The verified 726-bit example
at level L provides the current upper bound.
