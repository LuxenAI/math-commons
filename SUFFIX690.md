# Freeing two leading segments lowers the exact price to 690 bits

Keep only the last two expanded segments of the
[701-bit family](SUFFIX701.md). The first two segments can both vary.
Use the [paired Model 2 contract](README.md) and require the strict
optimum to first fit 10-L. Each of the four segments is nonempty
and starts with an ECI declaration.

| Segment | ECI | Expanded mode | Allowed text |
|---|---:|---|---|
| G | 29 | Ordinary Hanzi | Any ordinary Hanzi |
| A | 4 or 6 | Byte | Any non-ASCII singletons on the chosen page |
| S | 30 | Shared Hanzi | ‘¨·‘ |
| C | 22 | Byte | ЎА¤ЎЎ±¤Ў§¤ЎГЎУЎг°°ААРЏ |

The **least expanded price in this order with this ending is 690
unpadded bits**. Both choices for A attain it. The [previous
bound](SUFFIX701.md) fixed all of A, including its length and page.
Changing the ending as well allows [681 bits](681_L.md).
Historical priority is unverified.

The [examples](out/suffix690) have 22 ordinary Hanzi followed by
nine Byte words in A. Each input contains 57 scalars and 83 bytes.
The strict prices at narrow and middle widths are 1,857 and 2,185.
The former exceeds 9-L capacity by one bit and the latter fits
10-L by seven. Within each pair both readers recover the same text
at level L. The C++ reader also checks all raw bytes. The two
expanded symbols fit 5-L.

## Price and assignment bounds

Write g and b for the lengths of G and A. The fixed S C part has 26
scalars and 30 bytes. The narrow expanded price is 332 + 13g + 8b,
including 104 opening bits. Suppose it is at most 689.

Repeat the [ending search](SUFFIX701.md) on S C. Every preceding
expanded byte is at least A0 in hexadecimal. The checker excludes
all-implicit strict plans. For the middle-optimal strict spelling,
the unmatched expanded bytes on entry to S form one of 18 distinct
queues of length three to six. Each fixes a unique strict suffix.
Since A emits only single bytes, its input queue must be positive
and it must remain positive. In G the negative departure 82 would
be incompatible with the next G or A word. The same initial-word
test as before forces strict declarations from the start.

Let R be the minimum number of strict Byte assignment runs, using
the greedy intersections. Write N = 30 + 2g + b. For a strict word
x define d as its length minus one, discounted by one for a native
pair. Use D for total d, K for the number of eligible Kanji and J
for adjacent pairs of eligible Hanzi. Ignore any such adjacency
at the A S boundary. The checker verifies that assignment 20 can
occur only on eligible Kanji in G. Hence all those cells can use
narrow Kanji, saving three each against Byte with the same header.
By the [native price argument](NATIVE_PRICES.md),

    1,857 ≤ X ≤ 8N + 24R − 3K
    2,192 ≥ Z ≥ 8N + 32R − 5(g+4) − 4K + 5D + 2J.

The suffix requires at least three joins and incurs at least 20
units of 5D + 2J. Write j for total joins beyond those three.
Then R = g + b + 26 − 3 − j and the G A charge is at most

    2,192 − 8N − 32R + 5g + 4K.

These inequalities with 0 ≤ K ≤ g leave 510 count profiles and
38 length pairs.

## Checking all prefixes

For each G length i, retain the pending queue q, current common
assignment mask, joins, K so far and whether the preceding word
was eligible for Hanzi. At equal state keep the smallest 5D + 2J.
This preserves every continuation relevant to the tests. If
r = g − i cells are still missing, the Kanji count can rise by at
most r. The length of q can change by at most r in G. Every A word
can contract the queue by at most one, since every matching strict
word consists of bytes at least A0 and has length one or two.
Therefore

    max(0, 3−r) ≤ length(q) ≤ min(i, 6+b+r).

The checker keeps states meeting the charge, count and length tests
for at least one possible completion. Then it traverses A on each
page separately. A transition with strict word x and expanded byte
y replaces q by t, where q y = x t. Reverse the 18 ending queues for
up to nine steps using this equation and ignoring prices and masks.
At nine steps there are 172,895 predecessors on 4 and 185,218 on 6.
During the forward traversal require membership in the appropriate
reverse layer whenever at most nine A words remain. At the boundary
with S, append the full strict suffix and test both inequalities.
No candidate survives.

## Replay

After setup run `PYTHONPATH=.deps:. python3 -B suffix690.py`.
The [script](suffix690.py) verifies both constructions with the exact
optimizer, independent cuts and both readers. The
[transcript](out/replay-suffix690.txt) includes the traversal counts.
