# The exact price of losing one Kanji header

At versions 1–9 the minimum expanded price is **253 + 13k bits**
when the omitted Kanji segment has k cells. Exactly **4 ≤ k ≤ 123**
can occur at these widths. The first price is **305**. Here is the
scope of the minimum.

* Require a minimum declared plan in the [paired grammar](README.md),
  no ASCII and a strict base spelling with identical text and bytes.
  Ties between minima are allowed.
* Keep the maximal positive interval around an exceptional ECI 30
  middle dot, including both boundary words, as in [ONSET.md](ONSET.md).
* The only lost header or declaration must be one Kanji opening.
  Its length is 12 bits. All prices count data, headers and declarations
  before padding.

This is a lower bound over that family of plans. For example, a
different family in which the missing segment is Hanzi has
[a different minimum](CUT_PRICE.md). Historical priority is unverified.

See [the wider count widths](KANJI_WIDTHS.md) for versions 10–40.

## Why crossing costs 40 bits here

The declaration for the omitted segment must survive. Equal adjacent
labels merge, no count overflows at these widths, and an implicit
Kanji run cannot precede a declaration in this grammar. The omitted
Kanji must abut a retained Byte segment on page 20. The cut may
also omit some of that Byte segment. No complete intervening segment
can be lost. Converting the Kanji to Byte costs 3k data bits and
eliminates the 12-bit opening. Thus k ≥ 4.

Write x for each strict word and y for its expanded counterpart.
Orient the interval so the expanded length leads on both sides of
the dot. Reverse both word order and bytes when necessary.
On page 20, y has at most two bytes. No shorter x is a proper
prefix or suffix of y, in either mode. Hence the page cannot
start a positive interval, even by crossing from negative lag.
It must come last.

Let q be the unmatched expanded bytes entering the last step. The
catalogue gives the following complete table for x = q + y + r
with nonempty q and page 20 Byte output, in working byte order.

| Direction | q | Excess base bytes r | Rules |
|---|---|---|---:|
| Forward | EF BD | empty | 31 |
| Forward | EF | BD | 1 |
| Reverse | AF | empty | 1 |
| Reverse | BD | EF | 1 |

A nonempty r makes the lag negative. Every remaining step on this
side uses page 20. It can increase lag by at most one and would
have to reach zero by a y ending in a shorter x. This is impossible
by the same catalogue test. The full raw strings must agree, so
only the two aligned rows are usable.

## Exhaustion and a control

Use the [interval search and inverse bound](CUT_PRICE.md#exhaustion)
with page 20 Byte as the final label. Charge at least eight bits
for that word. There is no implicit end after the final declaration
in the working direction. The dot needs two subsequent steps costing
at least 40 bits altogether. The inverse search starts at q in the
table, leaves the first opening free and enumerates suffixes through
104 bits. It is used once the prefix costs at least the target
minus 104. All other pruning and dominance follow the same argument
as for page 29.

| Exit permitted | Ceiling | Direction | States visited | Lowest price found |
|---|---:|---|---:|---:|
| Alignment | 241 | Forward | 621,470 | 241 |
| Alignment | 241 | Reverse | 884,627 | None |
| Either | 201 | Forward | 9,567 | 201 |
| Either | 201 | Reverse | 9,111 | None |

The relaxation admits the following 201-bit path, written as pairs
of hexadecimal words x/y.

    D8/D8B7 B7/A1A4 A1/A1 A4/AA A1/A8 AA/A9 A8A9/EF EFBDBD/BD

Its expanded assignments are 26, 30, 22, 22, 22, 6, 6, 20. The
last word leaves BD unmatched. The aligned requirement therefore
raises the exact retained price by **40 bits**. Restoring the
Kanji segment costs at least 12 + 13k more.

## Attainment and physical size

Append k copies of 漢 to `ط·ĄĪĄЯҐпЅ｡`. The bytes are
`D8 B7 A1 A4 A1 CF A5 DF A5 EF BD A1` followed by k copies
of `8A BF`. The expanded plan uses Byte on 26, Hanzi on 30, Byte
on 6, 21, 22, 20 and finally Kanji on 20. The lag is positive at
the first nine cuts and aligns at the tenth. The Kanji segment
alone is omitted. At k = 4 an all-Byte ending ties. At k = 124
the lower bound exceeds the largest narrow capacity, 1,856.

| k | Level | Base bits | Expanded bits | Grid side |
|---:|---|---:|---:|---|
| 4 | M | 316 | 305 | 29 → 29 |
| 7 | M | 355 | 344 | 33 → 29 |
| 10 | Q | 394 | 383 | 37 → 33 |
| 14 | L | 446 | 435 | 33 → 29 |
| 17 | H | 485 | 474 | 45 → 41 |
| 123 | L | 1,913 | 1,852 | 57 → 53 |

Run `python3 kanji_cut.py` after [setup](README.md). The
[replay](out/replay-kanji-cut.txt) rebuilds the catalogue and
checks the control. For every k it exhausts both word factorizations
and whole-segment choices independently of the per-word optimizer.
The narrow base costs 264 + 13k. Whenever the base must move to
version 10 it is repriced at the wider counts. At each fixed level
the two readers check every version drop, plus both ties and the
base for k = 4. This gives 21 drops and 54 rendered symbols.
