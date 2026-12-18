# Bounding the cost of omitted words and headers

Use the [same grammar, payload and reader contract](README.md) as
the earlier version-10 tests. The symbols are QR Model 2 at a fixed
correction level. The following prices are tested immediately above
the [previous exclusions](REPRICE.md). The scores below measure
unpadded data bits or multiples specified in the formulas.

## Arithmetic

For each row, eliminate the copyable and incompatible implicit cases
using X ≤ 8Y/5 and [4Y−G ≥ 720](V10_LOWER.md), respectively. In the
declared case use the same price identities, count-width inequality
and [rounded bound](REPRICE.md) as before. The columns show counts
before these last two filters, after the first and after both.

| Level | Y | Byte and native | With a neutral segment |
|---|---:|---:|---:|
| L | 642 | 1,250 → 1,187 → 1,047 | 677 → 152 → 29 |
| M | 529 | 1,597 → 1,425 → 1,253 | 495 → 111 → 9 |
| Q | 427 | 1,418 → 1,237 → 1,069 | 322 → 69 → 0 |
| Q | 428 | 1,629 → 1,422 → 1,264 | 639 → 160 → 25 |
| H | 341 | 1,863 → 1,220 → 1,213 | 105 → 24 → 20 |
| H | 342 | 2,011 → 1,288 → 1,282 | 198 → 58 → 54 |

The global remaining score above the [pressure minimum](PRESSURE.md)
is below 936. A Numeric segment of a digits costs at least 702 extra
points. Its charge is 700 + 50 ceil(10a/3) − 166a. For a = 1, 2, 3
this gives 734, 718, 702, and increasing a by three adds two points.
The Alphanumeric minimum is 784 at one character. Its charge grows
by at least 84 at every subsequent step. A Byte ASCII scalar costs
234. Thus any neutral segment accounts for all ASCII and there is
at most one. The enumeration checks its header and rounded data cost
separately. The surviving rows have at most four ASCII scalars or
only digit ASCII. This permits the rounded bound without an
Alphanumeric correction.

## One omitted header

Let s be the spare score after deducting the ASCII and neutral
contributions as well. Charge 600 for a missing 12-bit header, 800
for a 16-bit Hanzi header, 24 per omitted native cell, and 264 per
exterior greedy join. Two missing headers are impossible. Test all
of the following alternatives, with J counting non-neutral headers
and declarations.

* Keep all J. Apply the classification in [NARROW_MORE.md](NARROW_MORE.md).
  At 84 and 96 the driver checks the existence of a non-ASCII
  singleton. At 76, 88 and 100 a Byte start requires t > 0. For the
  76-bit prefix test the driver also checks b > t after this exclusion.
  A neutral segment between two identical explicit labels would
  collapse to a free rotation in the pressure search, losing at least
  one more 12-bit header. This would cost at least 702+600 points.
* Keep J−12 when at least 76 and s ≥ 600. Require at least one
  retained native cell and at least h−floor((s−600)/24) in total.
  Keep the existing [endpoint check](REPRICE.md) for a retained
  price of 100. A missing Kanji header requires page 20 at a boundary.
* Keep J−16 when at least 76 and s ≥ 824. A missing Hanzi header
  requires at least one wholly omitted cell. Use an upper limit
  h−1 and a lower limit max(1,h−floor((s−800)/24)). These cases
  use flag 3 and skip the 100-bit endpoint check. An omitted
  declaration on its own could only cost 12.

In particular an expanded Hanzi segment between two identical labels
cannot disappear from the interior of an interval, since all its words
are non-ASCII. A merger across removed ASCII would cost the neutral
charge and a further header as above.

There can now be three exterior joins, so the GB search permits four
omitted singleton words. The unmarked Latin-1 bound uses up to four
unchanged words and a mismatch when s ≥ 792. In the test requiring
a single-byte page, replace d by 2 floor(d/2), since each changed
Shift JIS singleton costs exactly two. At J = 76 a multibyte word
in the first segment consumes at least one t. At most t−1 multibyte
words could therefore separate unchanged kana on the final page.
With at most floor(d/2) changed kana and u joins, there are at most
t+floor(d/2)+u unchanged ones. Count all multibyte words and changed
kana as well to get b ≤ 2t+2 floor(d/2)+u unless C is present. The number of multibyte words
used in the initial group at J = 76 is at least ceil(t/2) when C is
forced and d ≤ 2. Otherwise one would need a four-byte UTF-8 scalar,
whose only possible base spelling is the same four bytes, costing
three d units on its own.

## A sharper endpoint condition

Let the retained interval have full header price, a UTF-8 start and a
single-byte end. Write e, v and m for its used excess Byte bytes,
greedy joins and non-ASCII Byte count. Write dᵢ for its used d. Then

    t − e ≤ d − dᵢ,       b − m ≤ u − v + 2.

Every UTF-8 word is at least as long as any base alternative for that
scalar. The driver verifies this on the catalogue. Unlisted scalars
only have the UTF-8 spelling. From initial alignment the expanded side
cannot develop a deficit that crosses into the interval. Every
non-ASCII word omitted at this end must therefore be an aligned
identity. Such a word shares no native assignment and pays its full
UTF-8 excess in d. All words at the opposite end are singletons
and aligned, by the [endpoint argument](NARROW_HIGH.md). This proves
the first inequality. Both omitted pieces can use one Byte run each,
proving the second. Both arguments work when traversing in reverse.

At 342-H one relaxed path spent only two d units and one excess Byte
byte. Its profile allowed three d units and required four excess Byte
bytes, with a UTF-8 start and a page-22 exit. The missing three excess
bytes cannot be paid for by the single remaining d unit.

The search also simplifies UTF-8 identities. A multibyte UTF-8 scalar
has one lead and otherwise only continuation bytes, so it has no
nonempty proper prefix equal to a suffix, including in reverse. A
matching identity of length n therefore requires at least n pending
bytes. The compiled test checks lead and continuation ranges and
relaxes finer Unicode restrictions. In the special 76-bit search
with a forced singleton exit the prefix parser reads at most h bytes
when there are fewer than four compulsory shared cells.

## A shortcut for the last page

At L the search checks one more condition before the dot. Suppose
only one d remains and the header budget after entering the shared
Hanzi page leaves just one change worth 24 bits. A closing base word
can use at most two bytes. It must be longer than its expanded word,
so closure requires a singleton ending on the second byte of a
two-byte base word. The catalogue confirms that in forward order
these endings occur only on the 19 declared single-byte pages.
The [two-mark bound](PAIR_L.md) requires at least two d units on
any such exit. With zero remaining d the same conclusion follows.

For example, the 104-bit header pattern with 18 native cells, 37
non-ASCII Byte words, one excess byte, two joins, at most one d
and four Kanji went from 224,973,389 to 50,384 forward visits in
two local trials. Neither found a terminal. Visit counts depend on
the implementation and the lookup order. The search must finish every case.

## Two more tests at L

The search uses the [combined mark and byte price](QUEUE_PRICES.md)
when checking the final ECI 22 page. It also enforces the following
condition on the order of the ordinary GB2312 group.

Apply only to an optimal expanded plan with **all** its non-neutral
headers retained in the positive interval. At J = 92 a compulsory
single-byte exit C leaves the three declared groups on pages 29, 30
and C. Page 29 has one Byte segment and one ordinary Hanzi segment,
in either order. The other native cells form the shared Hanzi
segment S on 30. Write t for the exact number of non-ASCII Byte
pairs on 29. Each contributes one excess byte. The header-reduced
cases go through their own Tight searches without this restriction.

The interval begins in the first page-29 segment and contains its
boundary with the second. All expanded non-ASCII words on the three
pages have only high bytes. The initial residual is high as well,
and the queue stays nonempty until the final contraction. Its front
cannot match the first ASCII word inside the interval. Thus no ASCII
word intervenes at that boundary. An ASCII word immediately before
the retained part would not obstruct moving a pair at the interior
boundary. If the entire Byte segment, or all ordinary Hanzi, had
been omitted at the initial alignment, the retained header cost would
already have fallen by 12 or 16. Such a plan is outside this branch.

The Byte pair touching ordinary Hanzi cannot be strict. Otherwise
move it into that Hanzi segment, preserving page, scalar and bytes
and saving three data bits. Deleting an empty Byte segment would
save an additional header. Growth of the count by one fits at
these prices. The shift of a declaration to the first nonempty
segment does not affect any reader guess.

Within the retained page-29 words, indexed from 1, let l and r be
the first and last pairs outside the strict Hanzi rows. The existing
GB search retains the strict twin for every strict Byte pair, so
the non-strict pairs are exactly the page-29 Byte edges remaining
in the table. At the switch to S let n count the retained pairs
already seen and m the total number omitted from the start.

* Byte first requires 1 ≤ r < n and r + m = t.
  The preceding omitted words are all in Byte.
* Hanzi first requires n > t and l = n − t + 1.
  All t Byte pairs occur at the end of the retained page-29 part.

If only the first choice survives, require the exact omission count
m = t − r at the switch from S to C. If both survive the second
puts no further restriction on m. The number of retained pairs
including S is then exactly the total number of pairs minus m.

Two earlier checks save work. Once l exists and n−l ≥ t, the
trailing choice is impossible, and n > t prevents any later
non-strict word in a valid leading block. Reject unless the last
non-strict position plus an admissible m can equal t. When l does
not yet exist, at least t more pairs and one S word are needed in
the trailing order. In the leading order the first non-strict could
occur sooner. However if n+t already reaches the total pair count,
n may still be below t when the Byte block is long. For that reason
apply this second pruning rule only once n ≥ t as well.

At L the driver enables QR_ORDER and partitions the tests by t
before reducing them. At the other levels the old relaxed order
allows a larger t to cover a smaller one. As before, equal total pair
count and equal tail length are required. At t = 0 the new conditions
are inactive.

## Replay

Run `python3 additional.py` after the checks in README.md. It
regenerates each arithmetic profile and compiles the searches. Both
H prices are tested together. The Q rows are tested separately.
Each pattern runs in both directions.

| Level | Tested bits | GB cases | Header patterns | New lower bound |
|---|---:|---:|---:|---:|
| L | 642 | 24 | 47 | 643 |
| M | 529 | 19 | 87 | 530 |
| Q | 427 | 6 | 123 | 428 |
| Q | 428 | 4 | 141 | 429 |
| H | 341–342 | 36 | 380 | 343 |

The conclusions apply to the stated
grammars, and priority relative to unpublished and published work
remains unverified.
