# Version 10-L requires at least 641 expanded bits

Fix one nonempty text and payload under the comparison rules in
README.md. If the smallest base symbol at level L is version 10, its
narrow expanded price is **at least 641 bits**. Version 4-L holds 640.
The [687-bit construction](VER10.md) fits version 5-L, so the exact
minimum version is **5**. The minimum bit count remains in [641, 687].

Use [PRESSURE.md](PRESSURE.md), including its notation and its search
on the positive interval of a declared incompatible dot. The other
two branches already exceed 640. A copyable plan has X ≤ 8Y/5.
In the implicit incompatible case 4Y−X ≥ 704, so Y ≥ 641. Take an optimal narrow expanded
spelling and suppose 626 ≤ Y ≤ 640. The smaller prices have already
been excluded. We have X ≥ 1,857, Z ≤ 2,192, G ≥ 1,864 and
4X−3Z ≥ 852. Here G is the greedy Byte cover of the base spelling
that minimizes Z.

## Charging the part outside the search

The interval search alone forces at least 5,642 points. The entire
available score, 50Y−11G−6(4X−3Z), is at most 50Y−11×1864−6×852.
That leaves at most **742** points, even at 640.

[The neutral-mode lemma](NEUTRAL_L.md) separately excludes every
Numeric or Alphanumeric segment through 640 bits. Every omitted
header or declaration costs at least 600. At most one 12-bit header
can be missing. It then leaves at most 142 points. In particular
there can be no ASCII, no additional multibyte Byte word outside
the interval and no exterior greedy join. Without a missed header
the maximum possible counts are three ASCII Byte scalars at 234
points each and two exterior joins at 264 each. The integer test
below reduces the ASCII limit to two. We may add the charges for
disjoint pieces as in BRIDGE.md.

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

Enumerating the integer constraints in `profiles()` leaves **4,203**
profiles. Counts by price are as follows.

| Y | 626 | 627 | 628 | 629 | 630 | 631 | 632 | 633 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Profiles | 4 | 10 | 19 | 44 | 66 | 86 | 152 | 176 |

| Y | 634 | 635 | 636 | 637 | 638 | 639 | 640 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Profiles | 220 | 327 | 368 | 459 | 667 | 726 | 879 |

## Which segments can occur?

Some Byte segment must use a declared single-byte assignment C
(3–13, 15–18 or 21–24). Otherwise all singletons come from Shift JIS or
an unmarked Latin-1 prefix. In reverse the latter can only close on
residual 83 and cannot extend backward through an earlier Latin-1 step.
No earlier Latin-1 word can leave a queue ending in 83, even allowing
ASCII. At most three unchanged non-ASCII words can follow alignment
since another would require three saved openings. If an entire
unmarked Latin-1 prefix was omitted, its only possible first mismatch
is C3 against C3 83. No Latin-1 word can then follow it. Thus there
can be at most three initial unchanged words and one mismatch.

Each Shift JIS singleton is halfwidth kana. The base word is either
identical or a three-byte UTF-8 word costing two units of d. In the
Shift JIS Byte segments the number of identical words is at most the
changed ones plus the multibyte words plus the number of such segments
plus u. This follows by counting contiguous runs of identical spellings
on that page. Thus b ≤ 2t+d+u+floor((J−28)/12)+4, including all
multibyte Byte scalars. For J ≤ 84 the initial page, S and the
required exit leave fewer than 12 bits. Only the exit can supply Shift JIS and
there is no unmarked prefix, so the last two terms reduce to one.
Every surviving profile violates the resulting inequality.

A declared C must occur in the interval, since dropping a whole
declared page would cost at least 24 bits. Write R for the retained
header price, either J or J−12. A start in S would need another
page before returning to S, costing at least 28+24+28+24. With a
24-bit Byte start, the three required groups cost 76. With an ordinary
Hanzi start they cost 80. Another declared page costs at least 24.
Here are all remaining possibilities.

* R = 76 or 88 allows a leading Byte segment, S, and C. At 88 a
  reversed unmarked Latin-1 ending or an extra Byte header can occur.
  A change between ordinary Hanzi and Byte on 29 would instead cost
  40 in total for the two, giving R = 92.
* R = 80 or 92 allows ordinary Hanzi on 29, S and C. At 92 the first
  page also has a Byte segment under 29, in either order. The reverse
  orientation cannot start with 29. The first case has t = 0 and the
  second requires t > 0.
* R = 84 and 96 have no such decomposition. At 100, t = 0 is
  impossible. It would require an ordinary Hanzi start and leave
  20 bits that cannot be spent. A start in S needs at least 104.
  Thus at 100 we must start with a Byte segment. At 104, 108 and 112
  the search allows every possible start.

Adjacent pieces with the same explicit label can merge and save a
header. Inside the interval any unmarked prefix must occur at the
reverse end since a Latin-1 singleton cannot start a positive interval.

### One missing header

There are 33 profiles allowing R = J−12. The possible R values are
76, 80, 84, 88, 92 and 96 with counts 10, 7, 8, 3, 3 and 2. For each
we test the full price as well. A missing 12-bit header with the same
assignment would require a mode change on page 20 or 29. Page 20 is
absent in the listed patterns, and a missing Byte segment on 29 would
have a non-ASCII multibyte word, exceeding the spare points. An omitted
ordinary Hanzi header would itself cost 16. Thus only an unmarked
Latin-1 segment can be missing.

In the 80 and 92 cases it precedes the page-29 group. Its first
mismatch would leave 83 to be supplied by another Latin-1 word or by
the first page-29 word. Neither can supply it. It is therefore aligned
and identical, with at most one non-ASCII scalar since no exterior join
is affordable. The 76 and 88 tests need only that all native cells
are retained in S. This remains true with an omitted Latin-1 segment.

## Savings from aligned pieces and Kanji

A retained endpoint inside a native segment is aligned at the outer
edge of the interval. With a two-byte expanded word and a one- to
three-byte base word, a sign crossing there is impossible. A completely
omitted prefix of that segment can therefore be copied under 20 or 29
in one base Byte segment, as can a suffix. The only potential issue is
a second incompatible dot in an omitted S piece. That piece would have
to start and end aligned using only S. A positive interval around
its dot is impossible by the S start check and the absence of reverse
S starts. All other shared words have identical strict Hanzi bytes.

Suppose m native words are omitted altogether. They occupy at most two
pieces. Compared with paying one opening per non-ASCII scalar, these
copies save at least 24(m−2) bits. All other base words can be paid for
separately. This gives a feasible price at most G+24u−24(m−2), so
m ≤ 2+u+floor((G−1857)/24). If only an initial group under 29 can be
omitted, including Byte pairs, replace 2 by 1 and count all omitted
pairs. Its ASCII can be included in the same Byte segment.

A base Kanji word admits assignment 20 exclusively. A greedy Byte run
consisting entirely of Kanji can switch to native mode for three bits
less per cell. In a run containing other non-ASCII words, the number
of Kanji is at most the number of saved openings. A run with only
Kanji and ASCII loses at most one extra saving per ASCII scalar. Thus
the total Kanji count is at most floor((G−1857)/3)+u+a.

## Exhausting the patterns

For R = 76 or 88 every native cell is in S. At J = 76 the
[two-mark lemma](PAIR_L.md) forces d ≥ 2 forward and d ≥ 5 in reverse.
Together with the integer checks on all these patterns, we need
10 ≤ h ≤ 31, t+u ≤ 11 forward, t+u ≤ 10 in reverse and a ≤ 2. The program's `ByteStart` enumerates all possible
initial mismatches and continuations through S, allowing both types of
start and both orientations. The retained S segment must be complete
because it is between the other groups. Periodic extension of the
queue allows extra UTF-8 identities with a compatible lead byte.
Two free ASCII rotations are allowed. A UTF-8 prefix filter parses at
most seven known queue bytes as base words from the current segment
followed by S. Every valid path must consume these bytes in order,
since S alone has at least ten cells. Allowing partial words, extra
identities and free ASCII only reduces the necessary t. No marked S
of the required length survives.

For R = 80 or 92 the retained expanded words before C are two bytes,
first under 29 and then under 30. All bytes under 29, 30 and C in
non-ASCII expanded words are high. The first ASCII scalar cannot be
inside the positive interval since it would have to match the high
byte at the front of the queue. Neither end of the retained base
spelling is eligible Kanji. The first word is a singleton, and the
last spends at least one d, as checked in the forward catalogue.
There are no halfwidth kana. Every eligible Kanji has only assignment
20 for its bytes. Each such retained group can be changed to native
Kanji, saving three bits per cell. The search thus safely caps their
count at floor((G−1857)/3), since ASCII cannot split a retained run.

`GBStart` enumerates the initial residuals from 29. The expanded lead
can grow by just one per step, so the interval starts aligned. Keep
ordinary Hanzi and all non-strict GB2312 Byte options. For a strict
word in Byte mode the same pair in native mode is included for free
in the t counter. Ignore the order of these modes and cap the number
of pairs by h+t. Upon seeing the dot and reaching the minimum retained
pair count, try each final C. Of b Byte words, t are pairs under 29 and
b−t are singletons, including any omitted Latin-1 prefix. The suffix cannot cross to negative lag and
recover. After alignment all remaining words must be identical on
that page. At most two omitted joins permit up to three singletons
after alignment. If an unmarked prefix is also missing, there is no
omitted join and at most one singleton at each end. The search permits
up to three missing singletons in either case. When m initial pairs
are omitted their single opening saves 24(m−1) over separate openings.
Hence retained joins are bounded both by u and by
u+floor((G−1857)/24)−(m−1). Its cache compares the full queue, mask, page and
remaining length before using a failure obtained with equal or looser
caps. After removing dominated tests, 87 tests suffice.

A necessary condition for a C suffix makes this search faster. A
nonterminal step on C removes x from the front of the queue and appends
one byte y. Since the new queue is nonempty, x fits entirely in the
old queue. On a circle this operation contracts the adjacent bytes x
to y. Allow arbitrary rotations. For a final step x = q+y, add a rule
contracting q to a special stop symbol. The `Ring` chart computes every
symbol obtainable from each circular substring, using transitive
closure for single-byte substitutions and all binary splits for longer
words. A separate intermediate symbol represents the first two bytes
of each three-byte contraction. The real sequence of contractions
builds a tree of adjacent intervals. Its root spans the entire circle
in some rotation. Thus absence of the stop symbol at every root
excludes that page. Passing this check still requires exact queue
traversal.

The [two-mark argument](PAIR_L.md) also bounds any adjacent pair in
a final C queue. Apply it with each of three costs per step, 1+128d,
1+128k and 1+128(d+k), where k counts eligible Kanji. For a queue of
one byte use the single-mark distance. Each bound must fit the relevant
remaining budget. The code uses the maximum over pairs, without adding
overlapping costs.

For R = 100, 104, 108 and 112, `Tight` follows the retained interval in
both directions with explicit opening prices, t ≤ 4 and a ≤ 2. It permits
every periodic UTF-8 identity within that allowance and free ASCII
rotations up to a. In forward order the terminal must spend at least
one d. The catalogue also checks which pages cannot finish. Hanzi
eligibility uses the original lead byte in either orientation.

A state includes queue, base assignment mask, expanded mode and page,
headers paid, native count and dot flag. With these fixed, componentwise
smaller counts of Byte words, ASCII, t, u, d and Kanji dominate because
only their upper bounds are used. Before the dot reserve any necessary
opening for S and at least 24 bits to leave it. With exactly this much
left, only the current assignment and S can occur before the dot. An
unmarked state must still have at least one native cell available. The
test also reserves a header when more native cells must follow Byte
mode. The remaining header price cannot be 4, 8 or 20 since every
opening is a sum of 12 and 16. There are 66 parameter sets after
removing dominated cases.

In forward order, if only the S opening and a 24-bit exit remain
and t has been exhausted, apply the 292-point two-mark bound. The
last mode cannot be Kanji by the terminal check. Page-20 Byte
singletons cannot finish either. Every such x containing A4 has a
unique A4 as its last byte and y is A4. Thus A4 persists and cannot
be part of the terminal residual. The only remaining possibility is
a declared C. Once in a fixed final C, the three additional distances
above apply to high-byte queues. Neither direction admits a terminal.

Run `python3 bridge.py` for the score certificate and
`python3 narrow_l.py` for these cases. The latter regenerates the
transitions and compiles the independent, bounded C++ traversal. The
result is a lower bound across inputs. The verified 687-bit example
at level L provides the current upper bound.

## Replay totals

The combined replay found zero surviving terminals. It made 39,546,576
Byte-prefix visits, 142,144,395 visits across both directions of the
66 header tests, 630,055,385 GB prefix visits and 459,220,316 GB suffix
visits. These are visits, including repeated work. The state counts can
depend on the cache and C++ library. The code checks the number of
completed cases and their outcomes. For a positive check, run
`python3 v10_further.py` and `python3 area.py` to verify the version-5
construction and its entry in the full matrix.
