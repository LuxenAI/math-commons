# A lower bound from the current unmatched byte count

In row 12 of the [full 128-bit M550 search](FULL128.md), consider
any nonempty forward positive prefix in scan order. Write L for
the number of pending expanded bytes, n and m for the native cells
and Byte words already seen, d for the strict excess already used
and k for the observed eligible strict Kanji count. Then

    4(k + min(13 − n + L, 43 − n − m)) ≥ 15 + 5d.

This condition applies before the marked dot as well as after it.
It requires no information about the final page or remaining labels.

## Proof

There are 14 expanded native cells, 30 singleton Byte words and
no ASCII. The total strict minimum cover has at least 42 runs.
All labels are retained. At the start any omitted initial native
word is aligned, and its strict mask requires page 29. With no
omission, the first strict word is a positive H or S departure.
None of the five such spelling pairs admits the implicit Latin-1
page. The [middle-price bound](ASCII104.md) with no credit thus
gives, for final strict excess D and eligible Kanji count K,

    1728 ≥ Z ≥ 8 × 58 + 32 × 42 − 5(14 − D) − 4K.

Every forward terminal, allowing an exact return to alignment or a
crossing, costs at least one d and supplies no Kanji. Reserve this
word, so D ≥ d+1 and 4K ≥ 10+5D ≥ 15+5d.

The first expanded departure uses two bytes against one and starts
from alignment. Let E be the eligible strict count already seen.
The cumulative lengths of the two spellings give

    L = (2n + m) − (n + m + d + E).

All unobserved words, including any omitted prefix and suffix words,
can contribute at most 14 − D − E ≤ 13 − n + L more eligible words.
Independently, at most 43 − n − m unobserved words can be eligible
because of the reserved terminal. Apply both bounds to K − k.

This is a prefix form of [the queue word argument](QUEUE_WORDS.md).
The stated inequality is derived for the fixed arithmetic row and
the two readers. Historical priority has not been verified.

## Check

The contact of row 12 has 43 retained words. At step 18 the queue
is B7 C0 A8, with 12 native cells, six Byte words, one d used and
no observed Kanji. A completion needs at least five Kanji but has
room for at most four. This rejects the path 25 words before closure.

Run the [independent budget check](queue128.py) on the generated
catalogue. It checks five starting and 348 terminal spelling pairs,
the 18-word example and 185,532 relaxed budgets.

The C++ traversal using this prefix bound and the same no-credit
rule at alignment took 59,763,622 forward visits versus 65,680,163
with the earlier terminal test alone. This reduces visits by 9.0%
on row twelve. Both reverse counts are zero.
