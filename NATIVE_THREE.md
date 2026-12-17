# Exact cycle ratios at completed lead at most three

The [twelve-Hanzi cycle](NATIVE_DOT.md) achieves the best possible
long-run bit ratio at **all six width comparisons**. In particular,
every 540 aligned bits in a repeated wide cycle require at least
220 shifted bits at wide widths, or 216 at middle widths.

Use the [same 13,977 aligned native cells](NATIVE_LIMIT.md) and require
a declaration on each side. Keep the text, raw bytes and correction
level fixed. At every JS cell boundary the competitor may be up to
three completed C++ characters ahead. A pending UTF-8 prefix does
not count. Let X be the least aligned price and Y the price of a
competing reading. The following bounds apply to each shift, from
the departure to the first subsequent common boundary. Bands 0, 1
and 2 are versions 1–9, 10–26 and 27–40 respectively.

| X band | Y band | Necessary inequality | Attained cycle ratio Y/X |
|---|---|---:|---:|
| 2 | 2 | 27Y − 11X ≥ 2,512 | 220/540 |
| 2 | 1 | 5Y − 2X ≥ 441 | 216/540 |
| 1 | 1 | 43Y − 18X ≥ 3,775 | 216/516 |
| 2 | 0 | 135Y − 53X ≥ 11,254 | 212/540 |
| 1 | 0 | 129Y − 53X ≥ 10,702 | 212/516 |
| 0 | 0 | 243Y − 106X ≥ 19,865 | 212/486 |

The ratios are sharp for the formal prices of repeatable walks before
capacity limits. The additive constants need not be sharp. The
[finite QR examples](NATIVE_DOT.md) include the cost of the prefix
and suffix.

## A smaller graph that keeps every reading

Use the [complete local rules](native_limit.py) on the restricted
alphabet, including empty-queue continuations. The only opener leaves
± pending after ” on 15. Each later step consumes the queue head,
appends the new C++ output and updates the UTF-8 prefix. With the queue
empty and a prefix pending use the special rules that complete exactly
the current JS character. A negative lead cannot recover.

The [projection](native_three.py) keeps · and ・ distinct. It groups
the remaining scalars into twelve ranks. To find the ranks, consider
transitions c to t with complete boundaries and one output character,
excluding · on either side. Starting at zero, increase the rank of c
to at least the rank of t plus the following weight.

* Add 1 for Hanzi read on 30 whose aligned page must be 29.
* Subtract 2 for Kanji on 30.
* Otherwise subtract 5 for Hanzi and 4 for Kanji.

These ranks help distinguish long chains of Hanzi conversions on 30.
The proof needs only a consistent partition. Keep three prefix classes
for empty, nonempty with some transition to empty, and other nonempty.
Replace the symbols of **every** local rule by their classes, keeping
the ECI, native mode and set of aligned pages. This gives 1,514 rules.
The queue still holds up to three entries. Equality of actual symbols
implies equality of their classes, so each genuine walk projects to a
walk in this graph. Extra walks can only weaken the lower bound.

## Charging the two prices

For the aligned side construct a feasible plan. Kanji uses 20. Hanzi
uses 29 or 30 as required. A cell compatible with both keeps the
preceding Hanzi page. At the start of a Hanzi stretch defer the page
choice until the first forced cell, charging the initial declaration
and header immediately. An entirely undecided stretch can use 29.
Each new run costs 12 declaration bits plus its native header, in
addition to 13 payload bits per cell.

For the shifted side use the actual ECI and charge 12 on each change.
Open a native header on every change of mode or page. At narrow
widths a singleton Hanzi on 29 can save one bit using Byte. Grant
this discount on **every** shifted 29-Hanzi opening as a lower bound.
On the aligned side take the discount only when a forced 29-Hanzi
opening is immediately followed by a run change. This is always a
legal singleton. All other Byte alternatives are covered by the
[mode proof](NATIVE_EXACT.md). Thus our computed X can only be high
and our computed Y can only be low.

The [C++ verifier](native_three.cpp) closes this graph with the last
aligned label, the singleton flag and the last shifted page. The
aligned label also identifies the last native mode. There are 51,791
states and 1,270,096 edges. For each row with coefficients bY − aX,
compute integer labels d and verify on every edge of charges x,y

    d(target) − d(source) ≤ b y − a x.

The initial label is the charge for the opener. Both terminal labels
are at least the stated constant. Summing proves each bound.

For attainment use the cycle ·←·∩·℃·⊥·￥·＄. It returns to the same
waiting pair ·←. All its aligned cells force alternating pages 30
and 29. For each period this costs 12 declarations and 12 Hanzi
headers, with six singleton discounts at narrow widths. The shifted
reading uses 30 except for ℃ on 28, costing two declarations and
two headers per period. The actual prefix and suffix reach peak three.
Repeating with fixed ends makes the additive charges negligible and
proves that no larger slope can hold.

## Preliminary finite grid ceilings

The [exact prefix and suffix calculation](NATIVE_WINDOWS.md) strengthens
these ceilings and proves the sharp grid results at all four levels.

Adjacent shifts and aligned stretches can be priced separately.
The opening 15 and closing 26 cannot merge with neighboring aligned
pages or each other. Independently aligning the pieces gives an
upper bound on the aligned optimum. Ordinary aligned stretches have
nonnegative weight in every row. Repricing each aligned run at wider
widths adds at most five bits, while it costs at least 37 bits even
at narrow widths. Consequently a stream with at least one shift
satisfies the listed inequality at least once.

For a reduction from v to u, use X at the widths of v − 1 and Y at
the widths of u. Necessarily X ≥ capacity(v − 1) + 1 and Y ≤ capacity(u).
Every fitting price has sufficient count bits by the 13-bit payload
lower bound. Checking all version pairs gives **at most 16 versions**
at each level. Upper bounds on the area saved, rounded upward, are
61.05% at L, 60.31% at M and Q, and 60.65% at H. These are outer
bounds from the inequalities. No claim is made that each is attainable.

Run with [pinned dependencies](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_three.py

The [replay](out/replay-native-three.txt) records graph sizes, the
six potential checks and the exact fractions of area saved.
