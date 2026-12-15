# Equality forces a second, strict price

Use the text, raw payload, paired readers and strict and expanded
spellings of [the periodic bound](PERIOD.md). Fix count widths.
Require t ≥ 1 and an incompatible Hanzi cell. Suppose the expanded
spelling **attains the lower bound** Y for this t. What is the
least possible strict price X for an input with that property?

| Count widths | t = 1 | Every t ≥ 2 |
|---|---:|---:|
| 1–9 | Y + 50 | **Y + 74** |
| 10–26 | Y + 72 | **Y + 104** |
| 27–40 | Y + 70 | **Y + 102** |

These are minima over inputs, with a matching construction in
every entry. They use the same count widths for X and Y. A strict
price exceeding the capacity is an exclusion at those widths.

For example, at 40-Q an expanded equality spelling with t = 1,222
would cost 13,234. This is 94 bits under the limit, yet every strict
spelling would need 13,336 bits or more, eight over capacity.
At t = 1,221 the [strict symbol](out/period-fit/40-Q-base.png) fills
40-Q exactly and the [expanded symbol](out/period-fit/40-Q-expanded.png)
has 102 bits free. A different expanded spelling **above** its
periodic minimum is outside this exclusion.

## Two possible intervals

The [score proof](PERIOD.md) gives lower bounds on 3Y−32t.
Equality forces a forward positive interval and equality in both
its retained score and its omitted-material charge. In order of
total t residue 0, 1, 2 the allowed retained residues are
respectively {1}, {1}, {1,2}. The corresponding omitted scores
are 8, 0, and either 16 or 0. No reverse or implicit case meets
any of these bounds.

Reconstruct every shortest path from the inverse distances.
At a forward prefix ending on label a, try each possible next
assignment and mode b. If p points remain to pay, the suffix
with first label b, outstanding residue and mark flag must have
inverse distance

    p − opening(a,b) + opening(fresh,b).

Here openings are tripled. A cheaper suffix would give a cheaper
contact in the same relaxed search at the same residue. A more
expensive one cannot fit. The stored inverse search gives the dot
flag for the **suffix**, so on passing the dot test both possible
values for the remaining flag. Try all catalogue rules and missing
UTF-8 identities. No ASCII rotation can occur at equality. Its
erased, positive payload would be in addition to the necessary
residue charge. Each width takes 94 recursive calls. The traversal
fails explicitly if its call check is exceeded.

Exactly two paths survive at every width. Both enter and exit
aligned with no boundary crossing. The common last words below are
in hex, per scalar in physical order.

| Part | Strict words | Expanded words |
|---|---|---|
| First path opening | D8 B7 | D8B7 A1A4 |
| Second path opening | D8 B7 C2B7 | D8B7 C2B7 A1A4 |
| Shared remainder | A1 A4 A1B1 A4 A7A4 C3B8 | A1B1 A4 A7 A4 C3 B8 |

The openings decode to ط· and ط··. Both paths continue with
”¤§¤Гø. The expanded assignments are UTF-8 on 26 up to the
marked dot, Hanzi on 30 for that dot and the following quote,
Byte on 22 and finally Byte on 15.

## What the exterior must cost

A new data header alone would spend more than 16 points. A native
cell or a singleton Byte body would also spend more. There is no
free exterior on 15. Hence all omitted words extend the initial
UTF-8 segment. Each has two, three or four bytes. The exterior is
aligned as a whole. The strict spelling cannot use more than the
UTF-8 length at any of these scalars, so it must match each word
exactly. The catalogue checks that only UTF-8 can do so.

Removing this forced prefix leaves one strict factorization for
each core. [Whole segments](kanji_cut.py) give the following
strict and expanded prices.

| Core | Narrow | Middle | Wide |
|---|---:|---:|---:|
| Single dot | 232 / 182 | 280 / 208 | 280 / 210 |
| Double dot | 272 / 198 | 328 / 224 | 328 / 226 |

Both strict cores begin with D8 on page 24. A nonempty exterior
therefore adds one declaration and one Byte header to X beyond
its data price. In Y it adds only data. The difference grows by
24, 32 or 32 bits. At t = 1 the single dot has no prefix. At t ≥ 2
the single dot requires one, and the double dot already pays the
larger difference without a prefix. This proves the table. The
[single-dot construction](period.py) attains every stated minimum.

## The most extra bytes compatible with equality and two fitting symbols

| Version | L | M | Q | H |
|---|---:|---:|---:|---:|
| 9 | 151 | 113 | 76 | 52 |
| 26 | 999 | 768 | 537 | 418 |
| 40 | 2,188 | 1,722 | 1,221 | 928 |

In each cell the replay checks both readers on both symbols and
evaluates the next t. Each of the twelve strict symbols first fits
at the indicated version. Nine use the entire capacity.

## Two version steps at H

For a second family take t = 3q+2 and put q copies of U+1F600
before the double-dot core. For q ≥ 1 this pays the extra opening
twice in the strict difference relative to the single dot at t = 1.
At q = 8 the [552-bit strict symbol](out/period-fit/double-H-base.png)
needs version 8-H. The [454-bit optimum](out/period-fit/double-H-expanded.png)
needs 6-H. This saves 720 of 2,401 modules. The two spellings
preserve text, level and raw bytes. The single-dot construction
at the same t uses a different input. Its own strict price is
528, filling 7-H exactly, and its expanded price is also 454.

Among these two example families, the strict version changes on
149 (t, level) pairs, including four strict overflows. The count
is an arithmetic comparison of the two families. Only the selected
examples are rendered. Run `python3 period.py` and
`python3 period_fit.py` after [setup](README.md). See the
[paths](out/replay-period.txt) and [capacity replay](out/replay-period-fit.txt).
Historical priority is unverified.
