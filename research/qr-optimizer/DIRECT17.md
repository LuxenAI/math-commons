# A sharp reverse ending with mixed bytes

In a [positive interval](NARROW_L.md) read in reverse order, consider
the exceptional middle dot in S followed by zero or more shared
Hanzi cells and then just one declared single-byte page C through
the terminal. Allow arbitrary earlier labels, mixed high and low
pending bytes, and ASCII rotations. Hold text, raw payload and error
correction fixed in every complete comparison.

Count on C alone. Let m count non-ASCII words, d count excess
base bytes after discounting native pairs, and u count saved
openings by the [greedy mask intersection](WIDTHS.md) after deleting
ASCII. Then

    m ≥ 17,      d ≥ 5,      d + u ≥ 7.

**Each inequality is sharp locally.** The first two are attained
together. A second example attains the third with zero joins. The
incoming queue is free in these local results. Neither example is a
standalone symbol. The inequalities remain necessary in a complete
symbol, where there are further constraints on the incoming queue.
No priority claim is made.

## Counting the C words

In scan order the [intact pair](PAIR_L.md) A4 A1 survives until
entry to C. The entire queue after this pair consists of reversed
shared cells or ASCII rotations. This description works even if the
prefix of the queue was generated on Shift JIS and includes low
bytes. The [two-mark inequalities](pair_l.py) use all reversed C
rules, adding the relaxed crossings from [LAST_GROUP.md](LAST_GROUP.md).
Neither crossing page survives.

Use [ordered passes](ROUND_PRICE.md), with an automaton accepting
an arbitrary prefix followed by A4 A1 and the described suffix.
Allow ASCII passes for free. Every complete pass must rewrite at
least one high byte since a non-ASCII rule emits a high byte and a
low singleton can only rotate. Hence the height bound still applies.

| C assignment | Pair lower bound on d | Least m in ordered relaxation through 42 |
|---|---:|---:|
| 7 | 6 | 26 |
| 21 | 8 | >42 |
| 22 | 5 | 17 |
| 23 | 9 | 37 |

No global cap of 42 is assumed. A violation of m ≥ 17 would be
visible by then.

## Deleting low bytes without changing the cost

A violation of d + u ≥ 7 would have to use page 7 or 22. Read
in physical order starting at the terminal. The base lead is B0
or A0 respectively, with cost one d. Each C step consumes the first
pending byte as y and appends x. Delete low bytes everywhere. An
ASCII rotation disappears. Each non-ASCII y still has a matching
first byte, and every original x has at least one high byte.
The required prefix of the resulting lead at S is a sequence of
shared cells followed by A1 A4.

Preserve the original d and original assignment mask even if
deletion shortens x. Starting with the physical terminal's mask,
intersect greedily at each step. If the intersection is empty use
the new mask, otherwise keep the intersection and pay one join.
This minimizes runs and counts the same joins in either orientation.
The [reverse closure](reverse_shrink.py) keeps the smallest charge
per projected lead and mask. Its page 7 potential is recomputed
on these projected rules. It checks the same local inequalities as
the [high-byte proof](REVERSE_SHRINK.md).

Through charge six the pruned search of this relaxation visits
193 states on page 7 and 190,973 on 22, with no possible entry to S.
An interval known to have only high bytes has the stronger d + u ≥ 8
from the earlier proof. The seven-unit example below shows why one
cannot silently extend that stronger bound to mixed leads.

## Two local witnesses

Both use page 22. The table gives the pending queue on entry to C
in reverse scan order. In each case a preceding dot is possible.
Remove the final A4 A1 and prepend B7 to obtain the queue just before
the dot. Match base B7 and expanded A4 A1 in scan order.

| Incoming queue | m | d | u | ASCII |
|---|---:|---:|---:|---:|
| 98 81 98 81 A0 A4 A1 | 17 | 5 | 7 | 0 |
| EC A1 7D A5 AB 40 84 A0 42 84 A4 A1 | 24 | 7 | 0 | 2 |

The [checker](direct17.py) contains the full word lists and reads
them in physical order. For every word it checks the scalar against
the declared page and the exact set of base choices. It verifies
the nonempty lead at each step, all three charges and the payload
concatenation with the specified residual.

Run `python3 direct17.py`. In the interval search use
`-DQR_DIRECT17`. At exactly 100 opening bits in reverse, an extra
label between UTF-8 and S would leave only 24 bits after S. The
[last-group argument](LAST_GROUP.md) forces the direct C ending
there. If the remaining budgets cannot pay 17 words and seven
combined units, UTF-8 has to reach S immediately. This permits the
[known prefix test](PREFIX_PRICE.md) with up to five spare d.

In pattern 673 at 444-Q (eight native cells, 21 Byte words, nine
extra bytes, zero joins and five d), the 17-word test alone left
26,707,929 reverse visits. Using the combined charge with the
prefix test leaves 18,039,788.

## A forward test before the mark

With 100 retained header bits, suppose the scan has spent 48
before S or 76 on reaching S but has not seen the dot. There is
only room to continue the current label, use S if necessary and
open a final assignment. With fewer than 87 Byte words available
and at most five d, the [single-page tests](LAST_GROUP.md) and
[Shift JIS bound](SHIFT_EXIT.md) force a direct C exit with
at least three d.

Let a count remaining ASCII rotations. By [ordered passes](ROUND_PRICE.md)
reserve at least max(10,15−a), 10 or 9 non-ASCII C words at three,
four or five remaining d respectively. Let b be the remaining Byte
word allowance after this reservation, or zero if the current
label is native. On 26, 28 and 29 cap this b by the remaining
excess Byte bytes as each word has at least two bytes.

If h is the remaining native count limit and e the remaining d,
at most 2(h+b)+a+⌊(e−3)/2⌋ base bytes can be consumed through
the dot. Three-byte words require two d each. A four-byte identity
would require three d and is impossible before the reserved exit.
Every spelling of the dot contains B7 or 50. If neither occurs
in a pending queue at least as long as this consumption limit,
the interval cannot finish in budget.

Use `-DQR_REACH100`. On the 673rd pattern at Q 444 the forward
count fell from 465,104,306 visits to 231,591,594. The original
exclusion remains valid independently of this test.
