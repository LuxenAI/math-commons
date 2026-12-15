# Version 10-L requires at least 632 expanded bits

Fix one nonempty text and payload under the comparison rules in
README.md. If the smallest base symbol at level L is version 10, its
narrow expanded price is **at least 632 bits**. Version 4-L holds 640.
The smallest achievable version for this cell is still either 4 or 5.

Use [PRESSURE.md](PRESSURE.md), including its notation and its search
on the positive interval of a declared incompatible dot. The other
two branches already exceed 631. Take an optimal narrow expanded
spelling and suppose 626 ≤ Y ≤ 631. The smaller prices have already
been excluded. We have X ≥ 1,857, Z ≤ 2,192, G ≥ 1,864 and
4X−3Z ≥ 852. Here G is the greedy Byte cover of the base spelling
that minimizes Z.

## Charging the part outside the search

The interval search alone forces at least 5,642 points. The entire
available score, 50Y−11G−6(4X−3Z), is at most 50Y−11×1864−6×852.
That leaves at most **292** points, even at 631.

A Numeric or Alphanumeric segment would need an omitted header worth
at least 650. Every other omitted header or declaration costs at least
600. Hence every segment is represented in the interval. Only untouched
words within the first and last segment are possible outside. Each
ASCII Byte scalar costs 234 points, so at most one is possible. There
is room for at most one saved opening outside the interval, worth 264
points. We may add the charges for disjoint pieces as in BRIDGE.md.

## Arithmetic profiles

Let h be the number of native cells, n the total bytes in Byte mode,
a the ASCII count, b the non-ASCII Byte scalar count, t = n−a−b, and
u the saved base openings. Let d = h+t−U, with U the base native-eligible
count. For the total header and declaration price J we have

    Y = J + 13h + 8n
    G = 32n + 40h − 24(t+u+a)
    p = 8(2h+n) + 15(h+t−d) + 5a ≥ 4X−3Z ≥ 852
    f = 50Y − 11G − 6p = 50J + 24h + 174t + 264u + 90d + 234a.

All retained interval points are included in f. The interval proof in
PRESSURE.md drops all ASCII charges and uses actual base words before
bounding G and p by prices. Hence s = f−5642−234a ≥ 0. At most
floor(s/24) native cells can be omitted.

For clarity use **S** for the shared Hanzi segment under ECI 30. In the
positive orientation a Byte start uses 26, 28 or 29, always with a
multibyte word. A native start uses ordinary Hanzi under 29 or S itself.
In reverse only 26 can start. The two starts in S have residuals AE and
B1. Neither admits another S word. A dot therefore needs an earlier
group costing at least 24, its own 28, and a later group costing at
least 24. The sole reverse Latin-1 exception needs an intervening page
by BOUND352.md. Hence J ≥ 76 and is a multiple of four. The catalogue
assertions in narrow_l.py check the starts and the failure to continue S.

Enumerating the integer constraints in `profiles()` leaves 4, 10, 19,
44, 66 and 86 profiles at the six successive prices. The largest J is 104.

## Which segments can occur?

Some Byte segment must use a declared single-byte assignment C
(3–13, 15–18 or 21–24). Otherwise all singletons come from Shift JIS or
an unmarked Latin-1 prefix. In reverse the latter can only close on
residual 83 and cannot extend backward through an earlier Latin-1 step.
No earlier Latin-1 word can leave a queue ending in 83, even allowing
ASCII. At most two unchanged non-ASCII words can follow alignment
since another would require two saved openings. This gives at most three.

Each Shift JIS singleton is halfwidth kana. The base word is either
identical or a three-byte UTF-8 word costing two units of d. In the
Shift JIS Byte segments the number of identical words is at most the
changed ones plus the multibyte words plus the number of such segments
plus u. This follows by counting contiguous runs of identical spellings
on that page. Thus b ≤ 2t+d+u+floor((J−28)/12)+3, including all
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
* J = 84 and 96 have no such decomposition. At 100, t = 0 is
  impossible. It would require an ordinary Hanzi start and leave
  20 bits that cannot be spent. All surviving J = 100 cases have t = 1
  and start with a Byte pair. At 104 we have t = 0 and a native start.

Adjacent pieces with the same explicit label can merge and save a
header. Any unmarked prefix in these cases must occur at the reverse
end, since a Latin-1 singleton cannot start a positive interval.

## Exhausting the patterns

For J = 76 or 88 every native cell is in S. We need 10 ≤ h ≤ 29,
t+u ≤ 9 and a = 0. The program's `ByteStart` enumerates all possible
initial mismatches and continuations through S, allowing both types of
start and both orientations. The retained S segment must be complete
because it is between the other groups. Periodic extension of the
queue allows extra UTF-8 identities. The longest S containing a dot
has three cells forward and five in reverse in this relaxation.

For J = 80 or 92 the non-ASCII expanded words before C are two bytes,
first under 29 and then under 30. All bytes under 29, 30 and C in
non-ASCII expanded words are high. The first ASCII scalar cannot be
inside the positive interval since it would have to match the high
byte at the front of the queue. Neither end of the retained base
spelling is eligible Kanji. The first word is a singleton, and the
last spends at least one d, as checked in the forward catalogue.
There are no halfwidth kana. Every eligible Kanji has only assignment
20 for its bytes. Each such retained group can be changed to native
Kanji, saving three bits per cell. The search thus safely caps their
count at floor((G−1857)/3)+a, allowing an extra cell if ASCII occurs.

`GBStart` enumerates the initial residuals from 29. The expanded lead
can grow by just one per step, so the interval starts aligned. Keep
ordinary Hanzi and all non-strict GB2312 Byte options. For a strict
word in Byte mode the same pair in native mode is included for free
in the t counter. Ignore the order of these modes and cap the number
of pairs by h+t. Upon seeing the dot and reaching the minimum retained
pair count, try each final C. Of b Byte words, t are pairs under 29 and
b−t are singletons on C. The suffix cannot cross to negative lag and
recover. After alignment all remaining words must be identical on
that page. Since s < 264 in these cases, at most one non-ASCII word
can be omitted there. The search checks both allowed lengths with
the original caps on u, d and Kanji. Its cache compares the full queue,
mask, page and remaining length before using a failure obtained with
equal or looser caps. Twelve tests suffice after removing duplicates
and dominated cases. None admits a terminal.

For the remaining two header totals, `Tight` follows the entire
retained interval in both directions with exact opening prices. At
100, h = 18, b = 36 and at least 16 native cells are retained. At
104, h = 19, b = 35 and at least 15 are retained. In both cases u = 0,
d ≤ 1 and a = 0. After the first step every Byte word must be a
singleton. In forward order the terminal must spend at least one d,
so no earlier step may spend any. Determine Hanzi eligibility from
the original lead byte in either orientation. The state records the
queue, base assignment mask, expanded mode and page, headers paid,
native count, d and dot flag. A smaller Byte count dominates a larger
one because only its upper bound is used. Neither search admits an
endpoint with the required headers and native count.

Run `python3 bridge.py` for the score certificate and
`python3 narrow_l.py` for these cases. The latter regenerates the
transitions and compiles the independent, bounded C++ traversal. The
result is a lower bound across inputs. The verified 687-bit example
at level L provides the current upper bound.
