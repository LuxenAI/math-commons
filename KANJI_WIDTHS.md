# How many Kanji cells pay for switching modes?

Use the [same isolated Kanji cut](KANJI_CUT.md). Require a minimum
declared expanded plan with no ASCII, the exceptional middle dot, a
strict spelling of the same text and bytes and exactly one Kanji
opening lost when retaining the interval. Each row fixes the count
width. The price includes all declarations, openings and body bits
of the expanded plan before padding.

| Versions | Retained minimum | Kanji header | Possible omitted cells k | Minimum complete price | Least price |
|---|---:|---:|---:|---:|---:|
| 1–9 | 241 | 12 | 4–123 | 253 + 13k | 305 |
| 10–26 | 283 | 14 | 5–820 | 297 + 13k | 362 |
| 27–40 | 285 | 16 | 6–1,795 | 301 + 13k | 379 |

These are sharp over the stated family. A plan can be priced at a
larger count width even if a smaller symbol also fits. The upper
end of each interval uses level L and the maximum available capacity
at this width. The strict base price at that width can exceed capacity.

For the stronger condition of one byte per Byte-mode scalar, see
[the first Hanzi adjustment](KANJI_SINGLE.md).

## Why two declarations must follow the shared Hanzi

The argument excluding a crossing on page 20 in
[KANJI_CUT.md](KANJI_CUT.md) is independent of widths. Consider
the last contiguous group on assignment 20. Undo the final Byte
word, then undo any number of steps on 20, either Byte or Kanji.
From a known residual r remove y from the end of x+r whenever
this leaves a nonempty queue. Here x is the strict word and y
the expanded one. Reversing for the other orientation also reverses
both words. This gives the following entire closure, in scan order.

| Direction | First queue found | Others |
|---|---|---|
| Forward | EF BD | BD EF, EF BD BD EF |
| Reverse | AF | AF BD EF |

No shared Hanzi step can produce any of these queues from a
positive lead. Every shared step from the marked dot onward
has a positive lead before it. Thus some other assignment
intervenes between shared Hanzi and the last 20. The intervening
group and the final group are both declared. An unmarked Latin-1
end cannot intervene between two declarations. This is a statement
about the search direction, which can be opposite to symbol order.

At middle widths reserve 12 + min(20+8, 14+13) = 39 bits for a
first intervening assignment and its first word. At wide widths
reserve 40 by the same calculation with 16 in place of 14.
Reserve 12+20+8 = 40 for the last group on 20 in either case.
The dot itself costs 13 plus any needed opening and declaration.

## Exhaustion

Use [the interval search](CUT_PRICE.md#exhaustion) with the
preceding reservation before the mark. The inverse search covers
suffix prices through 120 without the first opening. For an
uncatalogued UTF-8 identity, the repeated queue in the inverse
search must give a lead byte C2–DF, E0–EF or F0–F4 in its original
byte order for lengths two, three or four. All continuations are
allowed. Every subsequent step still has positive cost.

| Width | Forward states visited | Minimum | Reverse states visited | Reverse result |
|---|---:|---:|---:|---|
| Middle | 2,561,451 | 283 | 3,787,980 | >283 |
| Wide | 2,510,798 | 285 | 3,723,628 | >285 |

A second way to check the wide lower bound is to reprice that
interval at middle widths. The marked segment costs at least two
bits less. All other openings cost the same or less. The search
prices word paths without requiring a feasible QR at the lower
width, so the change in physical capacity has no effect here.

Restoring the lost segment costs its opening H plus at least
13k data bits. Absorbing it into the adjacent Byte run would cost
16k data bits. Therefore 3k ≥ H. The merged Byte count fits the
field since both wider bands allow 65,535 bytes and the largest
symbol holds 23,648 data bits.

## One input pattern attains each row

Use `ط·ĄĪĄЯҐпЅ｡` followed by k copies of 漢, with the
[original prefix bytes](KANJI_CUT.md#attainment-and-physical-size)
then k copies of 8A BF. Every available spelling of 漢 has at
least two bytes. None can start inside the 12-byte prefix and
still match. Consequently the text prefix must consume exactly
12 bytes. Every remaining word must be 8A BF. The prefix forces
a declaration, so the only remaining choices are Byte or Kanji
on assignment 20.

At k = 4, 5 or 6 respectively, whole-segment enumeration gives
the prices in the first table. For a longer suffix, erase one
trailing 漢 from a minimum. This removes at least 13 data bits
and cannot add any headers. Conversely a minimizing plan ending
in Kanji extends at 13 bits per cell. This proves equality by
induction. The strict prices on this example are 264 + 13k,
314 + 13k and 316 + 13k at the three widths, by the same
argument. The largest k values follow by direct capacity tests.

| Fixed version Q | k | Base | Separate Kanji | Merged into Byte |
|---|---:|---:|---:|---:|
| 10 | 4 | 366 | 349 | 347 |
| 10 | 5 | 379 | 362 | 363 |
| 27 | 5 | 381 | 366 | 365 |
| 27 | 6 | 394 | 379 | 381 |

## When this changes the symbol

Run `python3 kanji_cut.py` and `python3 kanji_widths.py` after
[setup](README.md). The [wider replay](out/replay-kanji-widths.txt)
checks the first and last costs, the closure, both search directions
and all 12 threshold controls. It also tests each level at each
version 10–40. Whenever the expanded price fits but the base
price exceeds that version's capacity, the script independently
selects the first fitting versions and renders the pair. At
version 40 only the expanded symbol can be rendered in such cases.

| Expanded version | L drops | M drops | Q drops | H drops | Newly fits at 40 |
|---|---:|---:|---:|---:|---:|
| 1–9 | 6 | 5 | 6 | 4 | 0 |
| 10–26 | 21 | 20 | 24 | 23 | 0 |
| 27–40 | 15 | 15 | 17 | 13 | 6 |

The 169 version drops count distinct (k, level) comparisons.
The six new fits are separate. For example at 40-L with k = 1,795,
the prescribed bytes and text need 23,651 bits in the strict
grammar, three above the Model 2 limit. The expanded plan takes
23,636 bits and leaves 12 free. Both readers verify the decoded
text and correction level. The binary reader verifies every raw
byte. Historical priority remains unverified.
