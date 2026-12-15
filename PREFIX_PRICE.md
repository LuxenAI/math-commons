# A sharp two-unit cost before the shared Hanzi dot

Use the [same reversible QR comparison](README.md). Traverse the
positive interval containing the exceptional middle dot in either
direction. Suppose its first non-ASCII label is Byte and its next
one is the shared Hanzi label S containing the dot. Let a count
the excess expanded Byte bytes in that first piece above one per
non-ASCII scalar. Let v count the greedy base openings saved by
grouping non-ASCII words from the start through the dot.

**Then a + v ≥ 2.** This includes prefixes of longer intervals and
does not require the entire text to be in either label.

## A finite proof without a length limit

The [catalogue](NARROW_L.md) permits only assignments 26, 28 or 29
for the initial Byte label. Each non-ASCII expanded word on these
pages needs at least two bytes. If a were one, the first piece could
contain only one non-ASCII scalar. The only start is from alignment
with a one-byte base x and two-byte expanded y starting with x.
All possible residual bytes are high. Shared Hanzi always appends
two high bytes. No ASCII can therefore rotate before or inside S.

If v were zero, the assignment sets of every consecutive pair of
base words would be disjoint. Otherwise simply using a common
assignment for that pair saves a run. With q pending bytes, a shared
step is possible only when q+y starts with x and leaves a nonempty
residual. Test all such steps whose assignment sets are disjoint
from the preceding one. The dot itself cannot close this interval.

| Shared steps so far | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Forward prefixes | 11 | 1 | 3 | 6 | 5 | 2 | 0 |
| Reverse prefixes | 37 | 0 | 0 | 0 | 0 | 0 | 0 |

The search runs until the frontier is empty. None of these 65
prefixes reaches the dot. The [350-bit witness](H350.md) attains
equality. Its first three characters are `ط·‘`. The two spellings
begin with D8 B7 A1 and D8 B7 A1 A4 A1 AE. The one initial Byte
word spends one excess byte. On the base side D8 and B7 share
assignment 24, and there is no assignment for all three. Thus
one opening is saved.

## Ruling out a Shift JIS exit

At full header cost J = 76 with b > t, let b count non-ASCII
expanded Byte scalars, t their total excess bytes, u the total
saved greedy base openings and d the total base excess outside
eligible Kanji and Hanzi. The three labels are a multibyte Byte
start, S, and a Byte exit capable of singletons. The above
inequality applies even when the interval omits part of the first
label. Now count a on that entire label, which can only increase it.

Suppose the last page is 20. It uses at most t−a multibyte words.
There are at most floor(d/2) changed halfwidth words. Each has a
three-byte UTF-8 base spelling. The unchanged halfwidth words fall
into at most t−a + floor(d/2) + 1 groups, separated by changes or
multibyte words. All but the first in each group can save one
opening. Together they can use at most u−v joins since covers of
these pieces and of the prefix can be concatenated. Counting at
most t multibyte words over the whole message gives

    b ≤ 2t + 2 floor(d/2) + u + 1 − (a+v)
      ≤ 2t + 2 floor(d/2) + u − 1.

At Q with Y = 430 the profile h = 2, b = 28, t = 13, u = 0, d = 3
would require 28 ≤ 27. It must instead end on a declared single-byte
page C. This forces both native cells into S.

## Faster testing of a forced exit

At full J = 76 with C required, the [two-mark proof](PAIR_L.md)
charges at least 292 forward or 648 in reverse for 128 times d
plus the number of C words after the dot. If m Byte words have
already been used, reserve ceil((charge − (b−m))/128) units of d.
This is valid when some initial Byte words are omitted since b−m
only overestimates the remaining count.

When at most one further d remains before and including the dot,
parse up to the first 31 known bytes of the pending queue while
still on the initial UTF-8 label. A compatible continuation must
consume them as base words in UTF-8 followed by S, unless it reaches
the dot first. Words with d at most one have length at most two.
The replay includes the full reversible tables and every possible
omitted two-byte UTF-8 identity, charging one d for each identity.

For each known offset and allowance of zero or one d, keep the
minimum number of ordinary S cells before the dot or end of the
known prefix. A dot match costs zero further cells. A non-dot S
step adds one. At the same offset a UTF-8 parse can switch to S
when the minimum is strictly less than h, leaving room for the dot.
Otherwise it pays for another UTF-8 word. An ASCII step moves one
byte, free of charge. The last observed word may be partial. The
recurrence ignores constraints on later bytes and joins. Reject
only when every parse costs more Byte excess than remains.
The horizon limits a necessary test and never limits the path.

At M with Y = 531, h = 3, b = 39, t = 13, u = 0 and d = 4, the
forward branch took 104,518,444 visits before the new checks and
1,316,899 with them. Both runs exhausted that branch. Visit counts
depend on the implementation.

## Results

Run `python3 prefix_price.py`, `python3 expanded_prices.py` and
`python3 area.py` after the earlier checks in [README.md](README.md).
The replay uses the [same width, endpoint and omission tests](H350.md)
at the following prices.

| Level | Y | Slack | Profiles | Header patterns | GB tests | New floor |
|---|---:|---:|---:|---:|---:|---:|
| M | 531 | 940 | 1,748 | 151 | 26 | 532 |
| Q | 430 | 962 | 1,876 | 261 | 9 | 431 |

Both gaps remain open. All claims concern the stated grammars and
historical priority remains unverified.
