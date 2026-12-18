# A rounded bound for changing QR count widths

The comparison uses one text, one raw payload and one correction level
under [the stated encoder rules](README.md). Take X and Z to be the
minimum base prices at narrow and middle widths with count limits
relaxed. Choose a middle optimum using at least one ECI declaration
and having no two consecutive neutral segments (Numeric or Alphanumeric).
Compute N, R and U from this plan as in [the run bound](WIDTHS.md).
They count bytes, required Byte runs after deleting ASCII, and eligible
native words. Write G = 8N+24R. Let A count Alphanumeric segments
of **exactly five characters** in the chosen plan.

For every integer x ≤ X,

    4x − 3Z ≤ 8N + 15U − 4((G − x) mod 3) + 3A.

The remainder is in {0,1,2}. Thus when A is zero the rounding term
can remove four or eight points from an upper bound for 4x−3Z. The
earlier estimate in [BRIDGE.md](BRIDGE.md) also paid five extra points
per ASCII scalar.

The [mixed block bound](NEUTRAL_BLOCKS.md) removes the restriction
on adjacent neutral segments and tightens the estimate for each
Numeric to Alphanumeric switch in either direction.

## Why the assumptions matter

The neutral conditions are automatic when there are at most four
ASCII scalars. Adjacent neutral segments could merge as Alphanumeric
for at most 37 bits at middle widths, whereas two cost at least 40.
They are also automatic when every ASCII scalar is a digit. Numeric
is cheaper on every all-digit span and adjacent Numeric segments merge.
In both situations A = 0.

Taking the text `駅ط` and payload `89 77 D8` gives N = 3, R = 2, U = 1,
G = 72, X = 69 and Z = 79. The left and right sides agree at **all
three remainders**, with values 39, 35 and 31 at x = 69, 68 and 67.

Prepend ASCII `ABCDE` to both the text and bytes. Now G = 112,
X = 110 and Z = 122. Both prices use an Alphanumeric segment followed
by Kanji and Byte. Here 4X−3Z = 74 while the expression without 3A is
only 71. The coefficient of A is necessary. The two readers also
check the actual symbol at level H. The middle price is used for the
mathematical comparison even when the physical symbol fits narrow widths.

## Counting openings and converting modes

Let B count Byte **and** native segments, E the ECI declarations,
q the Kanji segments and k the native cells. Put D = B−R, e = E−R,
L = G−x and W = G+8R−Z. Each segment covers at most one piece of
a feasible run partition and each declaration opens a segment. Hence
D ≥ 0 and D−e = B−E ≥ 0. We never require e itself to be nonnegative.

For each neutral segment i write fᵢ for its narrow header plus data
cost less eight per character. Its excess at middle widths is fᵢ+2.
At middle widths a native cell saves three data bits relative to
Byte. A Kanji segment also saves six header bits, Hanzi two. For
q native Kanji segments and at most k−q Hanzi segments, these savings
are at most 3k+6q+2(k−q) ≤ 5U+4q. Thus

    W ≤ 5U + 4q − 20D − 12e − Σ(fᵢ+2).

For a narrow copy convert every Hanzi segment to Byte under its
existing assignment. Preserve the implicit Latin-1 prefix, including
each original guessed Byte segment. In this grammar the other implicit
roots cannot lead to a later declaration. Leave every neutral with
fᵢ ≤ 0 intact. For a neutral with fᵢ > 0, absorb it into an adjacent
explicit Byte or native segment if one exists. Convert that neighbor
to Byte if necessary, shifting its declaration across the ASCII run
when the run precedes it. ASCII has the same bytes on every page.
This does not change any implicit Byte spelling. A neighbor absorbing
two runs need only be converted once.

Call the absorbed set T and the kept set K. At most |T| Kanji segments
are sacrificed. Each remaining Kanji segment saves at least three
bits relative to narrow Byte. This gives a valid narrow price obeying

    3(q−|T|) ≤ L + 12D + 12e + Σ_K fᵢ.

Divide by three, round down, and upper bound the last sum's effect
using a separate ceiling for each kept segment. Substitution yields

    W ≤ 5U + 4 floor(L/3) + 4(e−D)
        + Σ_K (4 ceil(fᵢ/3) − fᵢ − 2) + Σ_T (2 − fᵢ).

* If fᵢ ≤ 0 write −fᵢ = 3m+r with 0 ≤ r ≤ 2. Its kept contribution
  is −m+r−2 ≤ 0.
* The positive values of fᵢ are 10 and 5 for Numeric and 11, 8, 6,
  3 and 1 for Alphanumeric. Every kept contribution is at most four.
  Each kept positive segment lacks an adjacent explicit segment.
  Since the plan eventually declares and has no adjacent neutral
  segments, it is immediately followed by its own undeclared Latin-1
  Byte segment. Their number is at most B−E = D−e. The term 4(e−D)
  pays for them.
* An absorbed segment contributes at most zero unless fᵢ = 1, which
  occurs only for five Alphanumeric characters. That costs one.

We conclude W ≤ 5U+4 floor(L/3)+A. Use G = 8N+24R and multiply by
three to obtain the displayed inequality.

## Application at version 10

Test one further expanded price per correction level. Set x to one
above version 9 capacity and z to version 10 capacity. The copyable
bound X ≤ 8Y/5 fails. So does the implicit bound from [V10_LOWER.md](V10_LOWER.md).
Even the earlier 4Y−G ≥ 704 suffices because G is a multiple of eight.

For declared incompatible plans use the arithmetic of [NARROW_L.md](NARROW_L.md)
and the single neutral segment enumeration of [NEUTRAL_L.md](NEUTRAL_L.md).
The global score allowance is below 884 at all four prices, so a
neutral segment still accounts for all ASCII if present. At each
entry the ordinary column counts profiles using only Byte and native
modes. The neutral column counts profiles containing a neutral segment.
Read each triple as initial count, count after the run bound, then
count after the rounded inequality.

| Level | Price tested | Ordinary | Neutral |
|---|---:|---:|---:|
| L | 641 | 1,155 → 1,112 → 998 | 314 → 71 → 2 |
| M | 528 | 1,246 → 1,106 → 992 | 240 → 63 → 0 |
| Q | 426 | 1,245 → 1,113 → 971 | 118 → 22 → 0 |
| H | 340 | 1,144 → 766 → 763 | 55 → 3 → 0 |

The script checks the assumptions before applying the rounded bound.
An entirely implicit middle optimum could be copied at narrow widths
for at most 8N plus 16 bits per scalar. In every profile reaching this step the result is below x,
a contradiction. Either there are at most four ASCII scalars or they
all belong to one expanded Numeric segment. At the last two neutral
profiles J = 84 besides the digit segment, which would require three
Hanzi segments and no Byte header. Their positive Byte counts make
that impossible.

## Interval checks

For every remaining profile the actual available score s is below 792.
Use the omitted-header and full-interval branches of [WIDTHS.md](WIDTHS.md).
The four-cell prefix test is used with limits 11 forward and 10 in
reverse, each allowing two ASCII rotations. The new search adds the
following checks.

1. At a retained header price of 100 the start is Byte on 26, 28 or
   29. With a singleton final page all h native cells must be retained
   even if a 12-bit header was missed. An omitted native header of that
   price could only be Kanji on 20. The omitted segment would have to
   share the assignment of an endpoint, because omitting a declaration
   too would cost another 12 bits. Neither endpoint can supply 20.
2. Some full J = 76 profiles exceed the usual prefix budget. All native
   cells belong to S and h ≥ 4 in the tested cases. Either C is forced
   or t+u ≤ 11 and b > t+d+u+1. In the latter case a Shift JIS exit
   with only singletons is impossible by the halfwidth run count.
   An exit with any multibyte word leaves at most 10 for the prefix,
   already excluded by the four-cell test. It remains to test C.
3. For those C cases the [pair lemma](PAIR_L.md) reserves at least
   two d units from the dot onward, five in reverse. There are fewer
   than 128 Byte words. Before the dot, stop when that reservation
   cannot be met. For an initial UTF-8 segment also check the first
   four pending bytes against the relaxed UTF-8 then S parser in
   `ByteStart`. At least four S cells remain, so a partial parse can
   stop there without requiring any byte of the final C segment.

### A shortcut at Q

One Q profile has J = 88, h = 2, t = 11, b = 28 and u = d = a = 0.
Its initial Byte group needs at least one excess byte. Without C there
are at most t multibyte scalars in total, at most t−1 of them on 20.
There are at most two Shift JIS Byte segments. Halfwidth singletons
must be identical since d = 0, and u = 0 prevents adjacent identities.
They number at most t−1+2. The [unmarked prefix bound](NARROW_L.md)
adds at most four more. Thus b ≤ 2t+5 = 27, impossible.

With C required, at retained price 76 the pair lemma already requires
positive d. At retained price 88 there are three declarations and four
data headers, exactly one Hanzi. The marked Hanzi and the first and last
declared Byte groups have no available second mode costing 12 bits on
their pages. Adjacent identical Byte labels can merge. The spare header
therefore has to be unmarked Latin-1, which can occur in the interval
only at the reverse end. The closing word needs the base UTF-8
spelling C3 83 in original order by the catalogue check in
`narrow_l.labels`. This costs one d and is also impossible. An earlier
run searched both retained prices explicitly and found no terminal
after 360,668,542 reverse visits in those two cases.

Run `python3 reprice.py` after the earlier replays in README.md. It
includes 216 checks on three positions for intervening ASCII and three
possible rounding residues, plus the five-letter example. The L, M, Q and H replays use respectively
23, 14, 10 and 2 GB searches and 50, 64, 118 and 93 other patterns.
The corresponding lower bounds are **642, 529, 427 and 341 bits**. The finite
search is specific to the stated grammars. Historical priority is open.

## Positive controls

Run `python3 interval_controls.py` to check that the search can accept
known solutions. The script verifies both actual symbols for each
version-10 example, regenerates the transition catalogue, and checks
the unique base factorization of the text and bytes. It feeds just
the transitions found in that example into the forward interval
checker. The checker can reuse those transitions freely. This checks
the search separately from the fixed-input optimality certificates.
All four tests reach a terminal with the measured counts and fail
to reach one with d set to zero. Removing the positive terminal cost
would contradict the forward catalogue.
