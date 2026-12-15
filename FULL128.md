# Full 128-bit openings at M550

Use the strict and expanded optimizers of [README.md](README.md),
fixing Unicode text, raw bytes, both readers and correction level M.
The strict version is 10. The [549-bit exclusion](ENDPOINTS.md)
allows testing the expanded narrow price exactly at 550.

The [arithmetic profiles](expanded_prices.py) have at most 136 opening
bits. A retained sum of 128 leaves no room for any omitted opening,
which would cost at least 12. Consider the three unflagged 128-bit
rows with 14 native cells, no ASCII, and resource caps B + T = 30
and T + U = 2. B counts non-ASCII Byte words, T their excess bytes
beyond one per word and U the greedy joins of the strict spelling.
Use b, t and u for the corresponding actual counts.

    550 = 128 + 13 × 14 + 8(b + t).

Both b and t must attain their caps. The proof uses only u ≤ U.

| Row | B | T | U | Allowed non-native excess d | Compatible profiles |
|---:|---:|---:|---:|---:|---:|
| 5 | 28 | 2 | 0 | 0–4 | 5 |
| 8 | 29 | 1 | 1 | 0–3 | 4 |
| 12 | 30 | 0 | 2 | 0–2 | 3 |

## Apparent contacts

The first apparent forward contact is the following declared spelling.
The three cells at assignment 30 include a middle dot.

| Assignment | Mode | Hexadecimal bytes |
|---:|---|---|
| 29 | Hanzi | A1B1 B1B1 A1C0 A1C0 A1B1 C0A1 A1C0 C0A1 A1A6 |
| 6 | Byte | C0 A1 A1 B7 A1 |
| 30 | Hanzi | A1A1 A1A4 A1A1 |
| 15 | Byte | C0 A1 CE A1 B1 A1 |
| 22 | Byte | CE A7 A1 DE C0 EE C0 FE C0 A2 C0 92 D0 92 C2 C2 A0 |

The strict optimizer and disjoint cuts give 1,376 narrow bits and
1,656 middle bits for this standalone interval. The expanded values
are 508 and 536. Its 12 native cells and 28 singleton Byte words leave
no place for the two extra Byte bytes. Adding only native cells cannot
repair this deficit. This rejects the contact as a witness for row five.

On row eight another apparent contact uses 11 native cells and
29 singleton Byte words. It has already spent one join. The strict
prices are 1,341 and 1,612. Expanded prices are 503 and 531.
This contact cannot supply the one required excess byte. The three
missing native cells would also need further joins by the bound below.

## A forward endpoint test

Consider only a forward interval reaching 128 header bits on a
declared single-byte page C, namely 3 through 18 excluding 14, or 21
through 24. All later emissions are singletons. At this point the
retained native count n and Byte excess e are fixed. Every omitted expanded
segment would cost at least one opening, so any omitted native words
or omitted multibyte words belong to the first segment.

The [initial-step catalogue](SHORT_LABELS.md) permits either a Byte
start on 26, 28 or 29, or a native start in ordinary Hanzi H on 29
or shared Hanzi S on 30. A Byte start already uses positive excess.
A native start cannot hide any excess before it. Hence every row
with T > 0 requires **e > 0** by the time the final C opens.

For a native start the omitted initial cells must align, as in
[the earlier prefix argument](WORDS104.md). In H a first strict
lead leaves 82. The next H word cannot absorb it. A first expanded
lead leaves A6, AE or B1. Reversing H steps from alignment gives
only D1 and E4. The lead changes by at most one on each H step,
so it cannot cross through zero without hitting it. The first
expanded lead within H is therefore the retained departure. In
S the only first mismatches are expanded departures leaving AE or
B1, and neither admits another S step. In both cases every aligned
cell has strict mask containing 29. Thus the 14−n omitted native cells
can be covered by one strict Byte run when nonempty. A Byte start
omits no native cells at all. If v greedy joins have already been
observed through the current word, concatenate the initial cover,
the greedy cover of retained words through this point, and separate
covers for all remaining words. This saves at least
v + max(0,14−n−1) openings. Hence require

    14 − n ≤ U − v + 1.

Both tests apply from the first word in C with all 128 bits spent.

## Middle-price test

When T ≤ 1 and the terminal is C, the retained interval has spent
all T. Any initial Byte start is on 26, 28 or 29 and every non-ASCII
word in it spends at least one excess byte. Thus no omitted initial
Byte word is possible. The only omitted initial words are the aligned
H or S cells described above. Every omitted trailing C word also
aligns individually since a singleton cannot increase the expanded
lead and the payload must end aligned. These omitted words contribute
neither d nor eligible strict Kanji words. If n < 14, the first
strict word is multibyte, ruling out implicit Latin-1 credit.

The full payload has 58 bytes and the strict greedy cover uses at
least 14 + B − U = 42 runs. Let k count the eligible strict Kanji
words seen in the retained interval. The
[middle bound](NATIVE_PRICES.md) gives

    Z ≥ 8 × 58 + 32 × 42 − 5(14 + T − d) − 4k − 12[n = 14].

The [implicit-plan test](EXPANDED_PRICES.md) bounds its narrow
price by 8 × 58 + 12 × 44 + 16 = 1,008, below 1,457. Hence the
strict middle optimum uses a declaration as required by the bound.
Reject when this lower bound exceeds 1,728.

A second contact on row eight has 14 native cells, 24 retained
Byte words, one spent join, one excess byte, d = 3 and k = 0.
The strict prices on the interval alone are 1,312 and 1,548.
The expanded prices are 510 and 538. A completion on this row
would require at least 1,736 strict middle bits.

The first contact on row twelve has 13 native cells, 30 retained
Byte words, two spent joins, d = 2 and k = 1. Standalone strict
prices are 1,429 and 1,701. Expanded prices are 537 and 565. The
missing initial native cell rules out the prefix credit. A completion
would need at least 1,744 strict middle bits.

This bound is attained by placing 我 at the head of that contact,
encoded as a Hanzi cell on page 29 with bytes CE D2. The
optimizer and the disjoint cuts give strict prices 1,469, 1,744
and 1,768, and expanded prices 550, 578 and 582. Both readers
verify the fixed text at M and the C++ reader checks all 58 raw
bytes. The pair uses strict version 11 and expanded version 5.
The 16-bit excess at version 10 makes this a near miss.

### All 7,104 initial Hanzi choices

Keep the 43-scalar row-twelve contact fixed. Instead of 我 one may
prefix any scalar in the strict ordinary Hanzi table using its own
two bytes. For each choice compare the same text, raw payload and
M correction level in the two grammars.

The [family replay](prefix128.py) checks that the unprefixed suffix
has no all-implicit factorization at alignment. For an implicit-only
plan, every first-word spelling is included among the explicit
possibilities or, for expanded implicit Hanzi, in the plain Hanzi
table. The first two words force the chosen two bytes. In fact every
alternative first spelling is either inconsistent with the raw
prefix or leaves no admissible spelling of the following ” character.
Thus all complete factorizations are declared. Their suffixes start
at the same byte and scalar cuts as in the original contact.

Every first word admits Byte and Hanzi on 29. In the expanded grammar
113 also admit Hanzi on 30 and the other 6,991 do not. Within each
class the first-word length and choices are identical. No first word
is ASCII or a byte order mark. There is no implicit prefix because
the first word has no undeclared assignment. Segment costs and the
disjoint-cut certificates depend only on the available labels and
lengths. The proof for one representative of each class therefore
gives the same exact prices for the whole class. The replay also
checks both readers on 我 and ”, one example from each class.

## Cache comparisons

Suppose a cached state dominates another in the original search.
It has no larger e, v, or Byte word count, the same retained native count and
the same label, headers, queue, and previous mask.

In forward order preserve whether e is positive. Applying the
same continuation preserves the positive-excess implication.
The common mask gives the same subsequent join costs. Decreasing v
only relaxes the bound on omitted native cells. In forward order
with T ≤ 1 require equal k. Smaller d then only relaxes the middle
price bound, and n agrees at every corresponding step. For the row 12
queue test the pending bytes agree. A smaller Byte word count can
only increase the allowance for unobserved eligible words.

The [checker](full128.py) verifies the twelve profiles, uniqueness
of the three affected rows, the endpoint facts from all catalogue words,
and the standalone contact prices by the optimizer and disjoint cuts.
Both readers verify the four standalone pairs at M. The checker
also tests 786 endpoint comparisons in the relaxed cache model and
1,770 comparisons of d at fixed k.

| Row | Forward visits | Reverse visits |
|---:|---:|---:|
| 5 | 9,407,262 | 97,483 |
| 8 | 27,069,891 | 7,062 |
| 12 | 59,763,622 | 0 |

The [queue bound](QUEUE128.md) cuts the row 12 forward count from
65,680,163 to 59,763,622. The [four-row replay](out/replay-M550-four.txt)
uses both the terminal and prefix tests. All three rows are excluded. The additional row 419 test in
[ASCII6.md](ASCII6.md) has a disjoint scope.

## Removing impossible partial matches

For every retained pattern and both orientations, a partial match
at nonempty queue q with strict word x longer than q means
q = x[:i], i = len(q). Write y for the expanded spelling. The
forward step tests whether x is a prefix of q+y or vice versa.
The same comparison applies to scan-order words in reverse. Thus
the first min(len(x)−i, len(y)) bytes of x[i:] and y must agree.
Discard a prefix entry failing this test on construction of both
the global and page-specific partial-match tables. No discarded
entry could have extended a path or produced a contact. All other
entries keep their order and neither complete-word table changes.

Before duplicate indexing by page, the 182,170 rules supplied
236,348 partial entries forward and 236,477 reverse. The prefix
test keeps 1,410 and 1,116 respectively. The checker directly
compares the test with both original prefix conditions at every
possible proper nonempty split.

After building the usual catalogue with the
[replay environment](README.md), pass its filename to the checker.
For example use the catalogue saved by the row-only command.

    python3 expanded_prices.py --case M 550 --tight --rows 5 5
    python3 full128.py .tmp/expanded-M550-rows-5-5-transitions.txt
    python3 queue128.py .tmp/expanded-M550-rows-5-5-transitions.txt
    python3 prefix128.py
    python3 expanded_prices.py --case M 550 --tight --rows 8 8
    python3 expanded_prices.py --case M 550 --tight --rows 12 12

These results concern the stated model. No historical priority is claimed.
