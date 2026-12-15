# Two restrictions on the last segment

Fix text, payload bytes and correction level as in [the comparison](README.md).
Use the positive interval of [NARROW_L.md](NARROW_L.md), with expanded
spelling ahead in the chosen direction. Write R for the retained cost of
headers and declarations, J for the full one. Let S be shared Hanzi on
assignment 30 and C one declared single-byte assignment. As in
[PRESSURE.md](PRESSURE.md), d counts the excess base bytes beyond one
per scalar, less one per native-eligible base word.

**R below 100 needs at least two units of d.** The claim allows both
orientations, ASCII rotations and arbitrarily many singleton words.
It concerns the interval containing the exceptional middle dot.

## Which word can end the interval?

With at most one d the base word x can have at most two bytes. To end
the interval it must have two, the expanded word y must have one,
and x must end with y. This step aligns exactly. Check all such
catalogue entries. In forward order only C works. In reverse, C or
an unmarked Latin-1 ending works. The sole unmarked ending is
83 C3 against C3 in reading order, consuming one d.

Each interval has an initial declared group, S, and a declared group
after S. A fourth declaration needs at least 100 bits by
[the header count](NARROW_MORE.md). Thus the sole final declared
assignment, if C, uses only Byte. The [two-mark argument](PAIR_L.md)
shows that S followed by C requires at least two d forward. For the
reverse estimate also allow the unmarked terminal as an extra
transition anywhere on C. This relaxes the problem since no
unmarked predecessor can leave 83 pending. The checker includes the
extra transition both in the graph and in its terminal conditions.

If the reverse ending is unmarked, the preceding queue must be 83,
with zero d left. Inverting q+y=x+r at r=83 yields only self-loops
on 20, 22, 23 and 24, and the predecessor F3 on 22. No ASCII
step can leave 83. Following the loops back, the queue must
eventually come from F3 on 22, so C is again necessary.

The reverse relaxation gives these minimum distances. Each column
uses its own edge costs. The other 15 pages have no path. The
zero-cost transitions in the first column allow any number of words.

| Final assignment | d | 128d + singleton count |
|---|---:|---:|
| 7 | 6 | 779 |
| 21 | 8 | 1,042 |
| 22 | 3 | 394 |
| 23 | 9 | 1,163 |

## Full price 88

Take J = 88, d ≤ 2, b non-ASCII Byte words, t extra bytes in those
words and u greedy joins. If C is absent then

    b ≤ 2t + 2 floor(d/2) + 2u + 2.

There are three declarations, four non-neutral data segments and
only one Hanzi segment. The first retained group starts in multibyte
Byte. It spends at least one t. The initial group and S cannot use
a second distinct 12-bit label. At most one Shift JIS Byte segment
can supply halfwidth kana. At most t−1 multibyte words there and
floor(d/2) changed kana separate runs of unchanged kana. Thus at most
t + floor(d/2) + u unchanged kana can occur. Count the changed kana
and at most t multibyte words as well. An unmarked Latin-1 prefix can
supply at most u+2 further singletons by [the endpoint argument](NARROW_L.md).
Using the full allowance u twice is conservative.

When this inequality fails, C is mandatory. A retained 88-bit
interval must then use the fourth data header for unmarked Latin-1
in reverse. C has no second mode. The reverse distances above
exclude this even at d = 2. If a header is omitted only R = 76
survives, with a Byte start, S and C. Only singleton words can
remain at the C end. By the pair bound, d ≤ 2 needs at least 36
non-ASCII C words. At least ceil(t/3) words are multibyte because
no Byte word exceeds four bytes. Hence the full 88-bit case can
be discarded when b − ceil(t/3) < 36 and C is mandatory.

## Forward price 104

Consider a forward search already on an intermediate single-byte
assignment D at 52 bits, with 104 required, no dot yet, t = 0,
d ≤ 3 and b < 36. The first segment must be Hanzi. Only S and a
final 24-bit opening fit after D. Kanji cannot end the interval
and Shift JIS singletons cannot eliminate the marked A4, so the
exit uses C. By the pair bound it spends at least three d after
the dot. Everything through the dot must therefore cost zero d.

All pending bytes stay high. Every expanded non-ASCII word here
has high bytes only. ASCII can only rotate an existing low byte.
Start with possible residuals A6, AE and B1. For each segment,
repeatedly add all bytes of y whenever the first byte of a
zero-d x is already in the set. Exclude low-byte x and ignore
identities, which preserve the multiset of pending bytes. Ignoring
the rest of the match enlarges the set. After Hanzi the set is
A1, A6, AE, B1 and C0. Apply the same closure on D, then S.
The only zero-d base spelling for the dot is B7. Only **D = 4 or 6**
can supply it. This is a necessary condition.

At 644-L the pattern with 20 native cells, at least 16 retained,
35 Byte words, no extra bytes, two joins, d ≤ 3, at most seven
Kanji and no ASCII took 537,473,525 forward visits without this
test and 1,617,265 with it. Neither search found a terminal.

## Version 10 results

Run `python3 terminal_price.py`, then `python3 expanded_prices.py`
after the earlier checks in [README.md](README.md). Arithmetic uses
[the extended exclusions](H350.md). Each retained pattern is tested
in both directions. The GB tests and both initial Byte checks are
separate. The first row uses the original profile filters.

| Level | Price excluded | Arithmetic profiles | Retained patterns | GB tests |
|---|---:|---:|---:|---:|
| L | 644 | 1,695 | 134 | 34 |
| L | 645 | 1,863 | 113 | 34 |
| L | 646 | 2,313 | 152 | 45 |
| M | 532 | 2,191 | 172 | 39 |
| M | 533 | 2,497 | 190 | 53 |
| Q | 431 | 2,275 | 268 | 17 |

Together with [the previous bounds](PREFIX_PRICE.md) this gives
L ≥ 647, M ≥ 534, Q ≥ 432. The best verified examples remain
687, 554 and 463 bits. H is [exactly 350](H350.md). All statements
are relative to the paired grammars. Historical priority is unverified.
