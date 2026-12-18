# A missing opening with one ASCII character

Use the [paired Model 2 comparison](README.md). Row 419 of the tight
550-M trial is a forward interval with 104 retained opening bits,
flag 6. This flag originates only from 116 opening bits with a single
12-bit omission in [additional.py](additional.py). The full profile
has 18 expanded native cells, zero non-ASCII Byte excess, at most
24 high Byte words, one allowed greedy join and at most one ASCII
character. Profile dominance preserves the native count in this flag.

The non-native data and any neutral header must cost

    550 − 116 − 13 × 18 = 200.

A lone ASCII character in Numeric or Alphanumeric would cost 18
or 19 bits, leaving a nonmultiple of eight. Thus there are exactly
24 high Byte words and one Byte ASCII character. The checker finds
eight compatible profiles.

## Where the missing cells can be

Write H for ordinary Hanzi on 29, S for shared Hanzi on 30 and C for
a declared single-byte page. With zero excess the forward departure
is in H or S, by [the catalogue](SHORT_LABELS.md). On entering C
with 104 opening bits spent, no retained native word can follow.
A wholly omitted Hanzi segment would lose at least 16 opening bits.
An omitted Kanji segment before H or S or after C would need both a
change of assignment to 20 and a mode opening, totaling at least 24.
An interior native word cannot disappear with an ASCII rotation.
Hence all omitted native cells lie in the initial H or S.

A single omitted 12-bit opening may permit an undeclared Latin-1
prefix. A first departure in that prefix requires strict C3 83
against expanded C3. No further Latin-1 word, H or S cell or ASCII
character can consume the remaining 83. An ASCII-only prefix aligns
directly. The [initial Hanzi argument](FULL128.md) therefore still
applies. An ASCII rotation cannot repair a pending high byte at
the start of H or S. Every omitted native cell aligns separately
and has strict mask containing assignment 29.

For n retained native cells and v joins through the current C word,
the single strict Byte cover of the omitted cells saves at least
max(0,18−n−1) openings. These add to v, so require

    18 − n ≤ 1 − v + 1.

A cached state with smaller v only weakens this check. No other
cache condition changes. The test affects just row 419 and its
forward orientation.

## Replay

The first relaxed contact at visit 1,386,077 used 12 native cells,
19 high Byte words and one join. The six missing native cells alone
would save five more openings. For the standalone contact the strict
narrow and middle prices are 1,064 and 1,274, with expanded prices
412 and 432. The two readers verify strict 8-M and expanded 4-M on
the same text and raw bytes.

The refined traversal excluded this row in 1,976,609 forward visits
and zero reverse visits. After the [setup](README.md) run

    python3 expanded_prices.py --case M 550 --tight --rows 419 419
    python3 ascii6.py .tmp/expanded-M550-rows-419-419-transitions.txt

The check uses the existing initial Hanzi lemma. No historical
priority is claimed.

## One missing opening at 663 bits for L

In [row 301](l663.py) of the 663-bit L search the original
opening cost is again 116, the retained cost 104 and the flag
six. There are 23 native cells, zero non-ASCII Byte excess and
room for at most 30 high Byte words, one ASCII character and
one greedy join. The remaining charge is

    663 − 116 − 13 × 23 = 248.

The ASCII character must be present, since 30 high Byte words
supply only 240 bits. A lone Numeric or Alphanumeric character
leaves a nonmultiple of eight, forcing one Byte ASCII and 30
high Byte words. The [profile replay](out/replay-L663-profile.txt)
recovers all eight possible source rows.

The same initial-alignment argument now gives 23 − n ≤ 1 − v + 1.
The relaxed contact at forward visit 7,475,955 uses n = 13 and
v = 1. Omitting ten initial native cells would force at least nine
additional joins. For the standalone 43-scalar interior the
[strict price](out/l663/strict.png) is 1,456 bits at 8-L and the
[expanded price](out/l663/expanded.png) is 513 at 4-L. Both readers
accept both symbols. This interior does not supply a strict 10-L
candidate.

The [refined replay](out/replay-L663-301.txt) excluded the whole
row with 14,563,336 forward visits and zero reverse visits. The
other 663-bit rows require separate checks. Run

    python3 expanded_prices.py --case L 663 --tight --rows 301 301
    python3 l663.py
