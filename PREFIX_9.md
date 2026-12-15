# Nine characters force 554 bits for a version 10-M base

Fix the first nine Unicode scalars and 18 bytes below. Allow arbitrary
completions of both strings and all segmentations in the [two QR Model
2 grammars](README.md). If the optimized base first fits version
10-M, the expanded plan costs **at least 554 unpadded bits**. Equality
holds for the [44-character, 63-byte input](554_M.md). Other prefixes
remain open. Historical priority is unverified.

~~~text
ط·”ぁ惜”惜”±
d8b7a1a4a1b1a4a1cfa7a1b1cfa7a1b1a1c0
~~~

After setup run both checks. The first checks the lower bound. The
second verifies the attaining plan and reads both symbols with the
same text, payload and correction level M. The grid drops from
57×57 to 37×37. The base costs 1,459 narrow and 1,727 middle bits.

~~~sh
PYTHONPATH=.deps:. python3 -B prefix_9.py
PYTHONPATH=.deps:. python3 -B v10_554.py
~~~

## Three byte endpoints

Assume a plan of at most 553 bits. Match all compatible scalar words
against the known bytes, allowing partial matches at the boundary.
No word straddles byte 18. The base has one path through byte 12.
[Disjoint cuts](cuts.py) give 264 narrow and 310 middle bits. The
expanded endpoints and minimum prices by active label are as follows.

| Bytes | Narrow bits | Label |
|---:|---:|---|
| 12 | 264 | Same spelling as the base |
| 16 | 214 | Byte on 15 |
| 16 | 238 | Byte on one of ten other single-byte pages |
| 18 | 148 | Implicit Hanzi with UTF-8 Byte |
| 18 | 200 | Declared Hanzi on 29 |
| 18 | 214 | Declared Byte on 29 |

Copying the rest of the base in Byte costs at most 24 per non-ASCII
word plus eight per byte, including any pending bytes. This is at
most four per expanded body bit plus eight per pending byte. All
counts fit. The 12-byte endpoint fails since 264+4(553−264) < 1,457.

## Using both version widths

Use the [11-character inequalities](PREFIX_11.md#combining-both-widths)
with a lead l of four or six. Let k count subsequent non-ASCII words,
k+u their expanded bytes, a the ASCII count and D = ceil(10a/3).
Let H and K count base Hanzi and Kanji eligible words. The eighth
base word forces 15. The ninth is B1, which can stay on 15 for the
264-bit narrow copy. The first eight words alone cost at least 302
middle bits. Count r assignment changes from 15 over the k high words,
ignoring the ninth assignment and ASCII. Ignoring that assignment can
only decrease the count. Its eight body bits remain in 310.

Write j = k−r and T = 1,457−264−8l. The bounds used by
[prefix_9.py](prefix_9.py) are

    S = 32k + 8(u+a) − T ≥ 24j
    K ≤ 2j + 2a + floor((S−24j)/3)
    H + K ≤ l+u−1
    310 + 8(l+k+u) + 32r + min(8a,15+D) − 5H − 9K ≤ 1,728.

Here j covers repeated assignments in the base copy. Every isolated
Kanji with no adjacent ASCII can save three bits. To erase the lead
at least one excess byte must be outside native pairs. Otherwise
the final decrease to zero would be a native pair ending in its
expanded singleton. No such pair exists in the mapping inventory.

## What happens at exact equality

For the 16-byte endpoint the pending bytes are CF A7 A1 B1. Staying
on 15 cannot reach alignment even within 42 high words, by [ordered
passes](ROUND_PRICE.md). A different active page or a later high
assignment change leaves at most 315 body bits.

For the 18-byte endpoint the pending bytes are CF A7 A1 B1 A1 C0.
The [implicit closure](PREFIX_26.md#no-declarations) reaches at most
three pending bytes. Three new openings leave too little body at
40/13 per bit. The same rate excludes declared plans with no high
singleton. Count assignment changes among non-ASCII words from
29. Two or more leave at most 305 body bits.

In both cases enumerate the inequalities above with
8k + 5u + min(8a,12+D) bounded by the available body bits.
Only these two rows survive.

| Lead | T | Body bits | k | u | a | j | K | H |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1,161 | 315 | 35 | 7 | 0 | 0 | 5 | 5 |
| 6 | 1,145 | 305 | 35 | 5 | 0 | 0 | 5 | 5 |

Both use the complete budget. Every expanded excess byte is in a
native cell. Only one base excess byte lies outside native pairs.
It must be a two-byte word at first alignment. The terminal
singleton inventory forces a declared single-byte page there.
All other base words are native pairs or singletons. Consecutive
base words cannot share a possible assignment. Joining even one
pair would save 24 against just 15 spare bits.

With a four-byte lead the seven native cells require a new page.
Only Kanji fits the available 24 bits for declaration and opening.
All seven cells must form the final run. It cannot shorten the lead
because every base word has at most two bytes. This would require
the already excluded alignment on 15.

With a six-byte lead, allow initial ordinary Hanzi and then two
changes each costing exactly 24. The two openings must be Byte
or Kanji. Try all five native steps with only ordinary Hanzi or
a final Kanji run, retaining every permitted base spelling with
no excess or repeated assignment. The initial Hanzi run cannot
exceed three cells. Thus Kanji is compulsory. If it follows the
singleton segment it must start aligned and stay aligned. Two
unchanged adjacent Kanji would share assignment 20. This leaves
only initial Hanzi, possibly empty, then Kanji and one final page C.

| Initial Hanzi cells | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| States after Hanzi | 1 | 1 | 3 | 3 | 0 | 0 |
| States after all five cells | 27 | 41 | 45 | 18 | 0 | 0 |

The 125 distinct queues retain low Shift JIS bytes where present.
On each of 19 C pages allow all zero-excess steps and the terminal
step of cost one. For every queue and page, some adjacent pair
or the wrap exceeds one in the [two-mark test](PAIR_L.md).

## One assignment change from the 18-byte endpoint

This leaves 329 bits. The [Shift JIS join test](PREFIX_11.md#one-change)
reduces the maximum remaining charge across 562 profiles to 1,136,
below 1,145. For the other 19 pages allow h ordinary Hanzi and g
Byte pairs on 29 before C. Put n=h+g and L=329−13h−16g−12[g>0].
The last subtraction is valid even for a Byte continuation because
the prefix ending in Byte already costs 14 extra.

The [entrance search](prefix_11.py) generates 653,354 paths with
at least six pending high bytes throughout. On C the lead cannot
increase, so it must reach zero before any ASCII. From then on
every word agrees. Apply the two-width bounds with m high C words,
k=n+m and u=n. Retain the [first copy bound](PREFIX_11.md#one-change)
1,145 ≤ 40n + L + 24m + 24. There are 10,636 price rows on 5,102
queues.

Track both steps and native savings in the [height calculation](681_L.md#computing-the-five-minima).
Permit every identity for padding, even on a page where a byte
lacks that identity. Each label now records height, steps minus
height and accumulated saving. On a binary contraction add five
for an eligible base Hanzi or nine for Kanji. All other contractions
save zero. Discard a label only when another for the same output
has no larger height or step difference and at least the same saving,
or when there is no room for the terminal step. The checker also
verifies a positive control with the [independent ordered passes](ROUND_PRICE.md).
At 554 bits ten more Hanzi and 25 C words fit, and the actual
seven-byte queue can earn at least ten bits of native savings.

| C page | Queues passing two marks | Reach alignment in time |
|---:|---:|---:|
| 4 | 164 | 0 |
| 7 | 4,739 | 0 |
| 21 | 117 | 0 |
| 22 | 5,102 | 333 |
| 23 | 18 | 0 |
| 24 | 14 | 0 |

Only two rows also earn the required savings. Here a stronger
suffix argument removes the extra 24. Let w ≤ m count high C
words through first alignment. Copy the base through this point
in Byte. If w < m, the cost of at most 24 to declare C and reopen
a split Byte segment is covered by 24(m−w). Otherwise all remaining
words are ASCII. Append any split Byte portion to the last copied
word in its active assignment. All later Byte segments can use
that assignment. Numeric and Alphanumeric keep their own headers
and packing. Neither case restricts the placement of ASCII or
requires a particular assignment at the cut. Consequently

    1,145 ≤ 40n + 32w + L − 8w + 24[w<m] ≤ 40n + L + 24m.

| Pending bytes in hex | n | L | m | ASCII | Upper bound |
|---|---:|---:|---:|---:|---:|
| A1 B1 A1 C0 CF A7 | 1 | 316 | 32 | 14 | 1,124 |
| CF A7 A1 B1 A1 C0 | 0 | 329 | 33 | 15 | 1,121 |

Both fall short, completing the exclusion at 553 bits.
