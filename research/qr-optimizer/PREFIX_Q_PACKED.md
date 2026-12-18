# A bound for packed intervals through lead three at 26-Q

Use the [paired declared model](paired.py) and the
[pinned reader assumptions](QUEUE_MEET.md). Take one interval between
successive joint alignments. Let Y be its standalone bit cost in
versions 10–26, including the first declaration, and r its number
of non-Byte segments. Use the [two charges](PREFIX_Q.md)

    S = Y − 24r,     Z = 2Y − 51r.

For an interval containing a packed word in a price-minimal plan,
**S ≥ 689** with no lead restriction. If additionally the maximum
completed C++ lead is at most three and S ≤ 952, then **Z ≥ 1,590**.
No sharpness claim is made. In combination with the
[unpacked bound](PREFIX_Q_MULTI.md), this leaves a 28-Q to 26-Q
improvement requiring an interval with **both** a packed word and
at least four completed characters ahead.

## Two packed capitals on assignment 25 are necessary

The [checker](prefix_q_packed.py) audits all 1,203,932 retained steps.
In 113,165 rows the number of queued capital letters increases by one.
Each is Kanji on assignment 2, 7, 9, 21, 22, 23, 24 or 26. No step adds
two. The 1,058 rows that decrease the count are all Alphanumeric on
25. Rotations preserve the count. The forced opening and ending have
no pending capitals. Since a packed step requires a queued capital,
the number of increases and decreases must be equal and positive.

On 25 there are no Byte words. Its UTF-16BE blocks have even byte
length, and every native word contributes two bytes. Every packed
word in the block supplies one nonzero ASCII byte. No such word
can produce a capital in UTF-16BE, since the high byte would have
to be zero. Hence each block consumes an even number of packed
capitals. The interval consequently needs at least **two producing
Kanji words and two packed capital letters on 25**. This count holds
for every peak lead.

## A nonnegative search for S

Use the [audited queue transitions](MULTI_LEAD.md), with the unfinished
prefix p and ordered string q of completed C++ characters ahead.
By [the packed alphabet check](PREFIX_Q_MULTI.md) the only packed
words possible are capital letters A–Z in Alphanumeric mode. Write
A for that mode. The following per-word charges underestimate S.
Each Byte word pays at least eight bits per byte up to a cap of 16.

| Mode | First word | Additional cost of continuing in this mode |
|---|---:|---:|
| Kanji | 3 | 10 |
| Hanzi | 7 | 6 |
| A | −3 | 8 |
| Byte | 8 or 16 | 0 |

For instance a singleton A costs 15 + 6 − 24 = −3 and the following
letters each cost at least five. For consecutive words of the same
mode and assignment add the continuation charge to the first-word
charge of each later word. For a change of assignment charge 12 in
place of any continuation charge. As both ends are native, charge
10 at each boundary between Byte and another mode to cover a 20-bit
Byte header. Ignore other Byte headers.

During each scan add three to the running total if its current final
word is A. Every transition now has nonnegative cost. Entering A
can be free. Leaving A subtracts three but the next non-A word
costs at least three. The [forced endpoints](BLOCK_FLOOR.md)
give a forward seed ” of 12 + 7 = 19 and reverse seeds 豈比亥 of
12 + 3 + 13 + 7 = 35 and 姣比亥 of 12 + 7 + 3 + 7 = 29. In particular
S ≥ 19 for any complete interval, even with unrestricted lead.

At an interior cut the two partial charges sum to at most S + 18,
including a duplicated declaration of 12 and up to three per side
for ending in A. Dropping any link across the cut can only remove
nonnegative transition costs. Thus the relevant sum is at most 970.

## Copying steps and dominance

Keep native identities as real moves. At empty unfinished prefix
allow a Byte rotation and, for a capital letter, an A rotation,
including when q has length one. For a Byte rotation take eight or
16 according to the copy table, with eight whenever a one-byte or
packed spelling exists. Keep the previous retained assignment across
rotations. At an A rotation also allow paying a declaration and
forgetting the assignment, marked by zero. When the remembered
assignment is zero, the next retained move pays no declaration.
It still pays a continuation charge if the mode is unchanged.

To see that a real path is covered in either direction, pay a
declaration at an A rotation whenever the adjacent assignments
actually differ and use the forgetting option there. A change of assignment
at a Byte rotation can be deferred to the next retained word or
omitted if the assignment is forgotten. A required charge at the
next retained change is thus covered by an actual declaration.
Two successive A words pay either the continuation charge or a
declaration. A retained A uses assignment 25 and an A rotation cannot
use 25. Thus whenever a retained A follows a rotation of the same
mode, even the full continuation surcharge of eight is covered by
a real declaration. Byte has zero continuation surcharge. This
accounts for every boundary and each declaration at most once.

At identical p,q record whether A has occurred. To replace a label
preserve a set flag and save at least

    12 [assignments differ] + 20 [modes differ].

The [checker](prefix_q_packed.py) tests every next retained label and
each of the three rotation options. After rotations the saving must
also cover the required credit between the two resulting labels.
For distinct labels the C++ test conservatively asks for three more
when discarding an A label. All transitions preserve the next p,q
independently of the previous mode and remembered assignment.

## Recovering the relevant graph

Perform three [scans](multi_lead.cpp) for each trial. The key is p and
the full ordered q. To match two labels require the same key, at least
one set flag, and a combined charge of at most T = F + R + 1.

| Maximum lead | S limit | T | F | R | Recovered keys |
|---|---:|---:|---:|---:|---:|
| Unrestricted | 688 | 706 | 310 | 395 | 0 |
| Three | 952 | 970 | 463 | 506 | 496 |

1. Search forward through F.
2. Search backward through R and continue through T, keeping each
   arrival above R only if matched by the first search.
3. Search forward again, now accepting only arrivals matched by the
   extended reverse search.

At every cut on a relevant interval a reverse charge above R
leaves a forward charge of at most F. The first search then supplies
the required match. Thus the reverse extension covers the entire
suffix at every cut. This in turn covers every required forward
arrival in the third pass. Replacing a label cannot lose a match,
because it can only reduce the continuation price at any later
cut and preserves the flag. All buckets are closed under zero
charges before advancing.

In the unrestricted trial the third scan is empty. This proves
S ≥ 689 for every packed interval. Each unpacked interval has S ≥ 531
from Z ≥ 1,061 and 2S = Z + 3r. Hence two or more intervals are
impossible for a 28-Q to 26-Q improvement. Even after allowing each
extra exterior a loss of four in S, two intervals already require
2 × 531 + 16 − 4 = 1,074, above 968. A remaining packed interval
must have at least 33 non-Byte segments, since 3r = 2S − Z ≥
2 × 689 − 1,280 = 98.

With the lead restricted to three the last scan retains 496 keys,
including 51 with lead one, 326 with
lead two and 119 with lead three. Restore **all** catalogued steps
between these keys. Allow Byte rotations on any assignment except
25 at the relaxed price and A rotations on every assignment except
25 for capital letters. There are no Byte spellings on 25 and no
aligned A reading there. Restore all declarations and mode labels.

## Repricing at Z

Start with 35 for ” on 15 and charge 24 per declaration. Native
segments pay 3 for the first Kanji cell or 11 for the first Hanzi
cell, then 26 per continuation. Byte pays twice the relaxed body
price plus 40 for an opening. A costs −9 to start and at least 10
per continuation. Neither a lead restriction nor a packed flag
alone guarantees cheapness at this price.

On assignment 20 adjacent singleton Kanji and singleton A, in either
order, can be joined in Byte for 20 + 24 = 44 bits instead of 27 + 21
= 48. Both words have exactly the same Shift JIS spellings in Byte.
This changes neither the JavaScript text nor the C++ byte stream,
even if the C++ boundary is shifted. Such a pair contradicts middle
price minimality. Track the first cell of a Kanji or A run on 20.
If the other run immediately follows that singleton, it must
continue for at least one more word before the next change.

A state now records the key, assignment, mode, singleton condition
and packed flag. The checker computes labels by repeated relaxation
and verifies the starting label and every edge inequality

    d(next) ≤ d(current) + transition price.

These inequalities certify a lower bound even with negative A
openings. Among 19,114 labels, completing the forced ending with a
set packed flag always costs at least 1,590 in total. This proves
the claimed exclusion. The calculation deliberately permits
combinations of steps that might not satisfy S ≤ 952 together.

Run `PYTHONPATH=.deps:. python3 -B prefix_q_packed.py` on a little-endian
system with a C++20 compiler. See the [replay](out/replay-prefix-q-packed.txt).
