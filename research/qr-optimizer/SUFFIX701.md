# An exact 701-bit threshold for one fixed ending at 10-L

Fix the following three declared runs at the end of a Model 2 encoding.
Prepend one declared run of **any positive number of ordinary Hanzi
on 29**. Use the [two grammars](README.md) and require identical Unicode,
complete payload and level L within each pair.

| ECI | Expanded mode | Text | Words |
|---|---|---|---:|
| 6 | Byte | ĀĀ÷ˇĀĄũˇĄĄ§ˇ | 12 |
| 30 | Shared Hanzi | ‘¨·‘ | 4 |
| 22 | Byte | ЎА¤ЎЎ±¤Ў§¤ЎГЎУЎг°°ААРЏ | 22 |

The [checker](suffix701.py) fixes the bytes of these runs as well.
Their concatenation has 38 scalars and 42 bytes. For a strict optimum
first fitting 10-L, **701 unpadded bits is the minimum price of this
expanded pattern**. This concerns a fixed ending. The
[681-bit example](681_L.md) uses another ending.

| Ordinary Hanzi | Expanded bits | Strict narrow | Strict middle | Strict fit | Expanded fit |
|---:|---:|---:|---:|:---:|:---:|
| 19 | 675 | 1,860 | 2,196 | 11-L | 5-L |
| 21 | 701 | 1,864 | 2,190 | 10-L | 5-L |

Each row gives a different input. At 675 bits, even replacing the
entire first segment cannot remove the four-bit excess over the
10-L capacity while keeping the strict price above 9-L capacity.

## Work backward through the fixed part

For g ordinary cells the expanded price is
104 + 13(g + 4) + 8·34 = 428 + 13g, so it suffices to exclude
1 ≤ g ≤ 20. Reverse the known 38 scalars, matching every strict
word against the 42 known bytes. Bytes projecting beyond the left
edge of the known part come from ordinary Hanzi and must be at least
A1 in hexadecimal. The checker allows either spelling to lead.
It finds no entirely implicit strict path. Each of the 80 remaining
paths needs a distinct queue of four to six bytes left over from
the ordinary Hanzi. These are bytes already emitted by the expanded
encoding and still to be consumed by the strict one.

At alignment, an ordinary Hanzi cell can match a two-byte strict
word on 29, leave AE, A6 or B1 after a strict singleton on 9, 21
or 15 respectively, or fall one byte behind. In the last case the
unmatched strict byte is 82. It cannot start the next ordinary cell
and cannot enter the fixed part. No aligned first cell or positive
departure admits a strict Latin-1 singleton prefix. Thus declarations
are required from the first word.

## Search forward through the unknown part

Use an optimal middle-width strict factorization. Let R be the minimum
number of Byte assignment runs, found by greedily intersecting the
allowed pages. A failed intersection starts a new run. Each successful
intersection saves one run and counts as a join. The greedy rule is
optimal because shortening an initial run cannot reduce the number
of runs needed for the rest. Each ending has at least three internal
joins, even with a fresh start.

With N = 42 + 2g, copying as Byte gives X ≤ 8N + 24R at narrow widths.
All counts fit. There are no ASCII or U+FEFF scalars. Every candidate
requires X ≥ 1,857. Before joins the right side is 1,248 + 40g, so
the prefix can have at most four joins for g ≤ 20.

For a strict word x let d count its length minus one, less another
one if eligible for a native mode. Write D for the sum of d, K for
the number eligible for Kanji, and J for adjacent pairs of eligible
Hanzi. There are g + 4 − D native-eligible words by the total length.
The [adjacent native price bound](NATIVE_PRICES.md) gives

    Z ≥ 8N + 32R − 5(g + 4) + 5D − 4K + 2J.

Indeed a middle-width Kanji can save at most nine bits and a Hanzi
five relative to Byte. An adjacent eligible Hanzi pair belongs to
one forced assignment block and loses two bits of potential saving.
The first word of every fixed ending is ineligible for Hanzi.

For a pending queue q and a strict word x paired with an expanded
ordinary word y, keep r if q y = x r. Each step shortens q by at most
one. Discard a queue longer than six plus the remaining number of
possible steps. At each depth and fixed queue, common assignment mask,
join count and previous Hanzi eligibility, retain the smallest
5D − 4K + 2J. Future costs and the narrow test depend only on those
stored variables. Test every depth against the 80 endings. The only
states passing the narrow copy test are one at 19 cells with Z ≥ 2,196
and two at 20 cells with Z ≥ 2,209. All exceed 2,192. The first row
above attains 2,196. Adding a twenty-first cell to the allowed length
range permits the second row and proves sharpness.

## Replay

Run `PYTHONPATH=.deps:. python3 -B suffix701.py` after setup. The
[log](out/replay-suffix701.txt) records both readers on both
[examples](out/suffix701), including checks against the exact
optimizer and [independent cuts](cuts.py) at all three widths.
Historical priority is unverified.
