# A 40-bit checkpoint in 104-bit forward intervals

Use the [paired reader contract](README.md) and a forward positive
interval retaining all 104 opening bits, flag 1. Assume positive
non-ASCII Byte excess t and total base excess d below 20. ASCII
is allowed. At **40 opening bits spent, the only possible continuation
is from ordinary Hanzi to Byte on 29, shared Hanzi and a final
singleton page**. In particular at least one Byte excess unit must
remain.

## Label costs

Write H for ordinary Hanzi and G for Byte on 29, S for shared Hanzi,
F and T for Byte on 26 and 28, B and K for Byte and Kanji on 20, and
C for any declared single-byte page. The [checker](words104.py)
enumerates actual labels using the [short layout rules](SHORT_LABELS.md).
It allows either alignment or a crossing at each endpoint. An initial S
cannot contain the marked dot by [the departure check](QUEUE_WORDS.md).
For a single assignment after the marked S, the
[exit bound](SHIFT_EXIT.md) rules out every multibyte page here.

At 40 bits the prefix must be H G or G H. H G can only finish
by S K B, an excluded exit on 20. G H can finish either that way
or via G S followed by a single assignment. Only G H G S C remains.
Each G word costs one t. Similarly, being on K after the dot at
92 bits would require a final B on the same assignment as K, with
the entire exit on 20.

A Byte label at 80 or 104 bits after the dot leaves no possible
native continuation. In particular, B K B as a possible final group
of cost 24 after B is again excluded. Any omitted native cells are
in the first segment. For H see [the aligned prefix
argument](FORWARD_GUARD.md), and for S see [the zero-excess
case](QUEUE_WORDS.md). The departure arguments use only the
initial segment and remain valid with excess in other Byte runs.
All omitted cells have strict mask containing 29. If N native cells
are still unaccounted for, require at least N−1 unused joins.

## Parsing the direct ending

Check an unmarked label other than S at 52 bits, or S at 80.
The only remaining changes are to S if needed, then C. At up to
36 remaining Byte words and eight remaining d, use the
[direct parser](WORDS100.md). After all t is spent, B can emit only
halfwidth, and F, T or G cannot emit another non-ASCII word. Skip
the parser on these four labels if t remains. An active H can
continue, with the same eligibility and length bounds as S.
While ASCII is available, require a high queue and high future
emissions, so skip K and any queue containing a low byte.

When opening C, leave no more unaccounted native cells than
allowed by both the minimum retained count and the unused join
budget plus one. With H active at 52 bits the only prefixes are
F H and T H. These have Byte endpoints, requiring every native
cell to be retained. Each check only becomes weaker, or is bypassed,
when remaining allowances increase. In particular the 40-bit test
rejects exhaustion of t and never requires a minimum spent t.

## Positive control and timing

Split the first run of the [374-bit fixture](BSC_PRICE.md) at Q
into two G words, two H cells and five G words. The three runs add
28 opening bits and save six body bits. The split plan therefore
uses 396 bits in version 5. The strict and expanded minima remain
856 and 374 bits, versions 8 and 4, for the same text and bytes.
Both readers verify the [strict](out/words104/strict.png),
[expanded](out/words104/expanded.png) and [split](out/words104/split.png) symbols. The split checks a possible
route through 40 bits, without requiring the split to be optimal.

After [setup](README.md) run `python3 words104.py`. The
[replay](out/replay-words104.txt) checks the Hanzi trie entries,
live suffixes and negative controls. Enable `QR_WORDS104` with
`QR_QUEUE_WORDS`. The following counts use identical input rows
from the 660-L trial before and after enabling the guard.

| Row | ASCII | Forward before | Forward after | Reverse both |
|---:|---:|---:|---:|---:|
| 200 | 1 | 15,744,901 | 11,972,771 | 24,108 |
| 208 | 0 | 72,903,358 | 6,335,963 | 346,877 |

Run `python3 expanded_prices.py --case L 660 --tight --rows 208 208`
with the guard, or use 200 for both indices. Row 208 includes a
retry with exact Byte counts only in the first build. These are
partial results and no historical priority is claimed.
