# Eleven fixed characters force 554 bits at 10-M

Fix the following prefixes of the Unicode string and raw payload.
Allow arbitrary continuations and preserve both complete strings and
correction level M under the [paired Model 2 rules](README.md).

    ط·”ぁ惜”惜”±惜§
    D8 B7 A1 A4 A1 B1 A4 A1 CF A7 A1 B1 CF A7 A1 B1 A1 C0 CF A7 A1 EC

**When the strict optimum first fits version 10, the least expanded
price over all extensions is 554 unpadded bits.** Both encoder
segmentations are free. The [554-bit input](v10_further.py) has
exactly these 11 initial characters and 22 initial bytes. The replay
checks 1,459 strict bits at narrow widths, 1,727 at middle widths and
554 expanded bits at narrow widths. The optimizer, disjoint cuts,
expanded projection and both readers confirm the comparison.

The [previous 554-bit bound](FORWARD_M.md) fixes a family of expanded
segment orders and permits arbitrary inputs. Here we use that result
for one case and rule out every other order for the displayed prefixes.
A smaller version 10-M example would have to change at least one of them.
Historical priority is unverified.

Run `PYTHONPATH=.deps:. python3 -B prefix_m11.py` after the checks in
[FORWARD_M.md](FORWARD_M.md) and [IMPLICIT_PRICES.md](IMPLICIT_PRICES.md).
See the [checker](prefix_m11.py) and [replay](out/replay-prefix-m11.txt).

## The eleven-character cut

Suppose an expanded plan costs at most 553 bits. Write X, Z for the
strict narrow and middle minima. We need X ≥ 1,457 and Z ≤ 1,728.
The expanded price bounds the total raw length by 165 bytes, enough to
respect all count limits in the constructions below.

Match every possible word of the prefix against the prescribed bytes.
No match can run into an unknown byte. The only strict factorization
of the first eleven characters is

    D8 B7 A1 A4A1 B1A4 A1 CFA7 A1 B1 CFA7 A1B1.

The first word forces a declaration on 24. There are nine greedy
assignment runs, three Hanzi-eligible strict words, no Kanji and a
final assignment mask containing only 28. Keeping the cheapest price at
each offset, assignment and mode gives all expanded prefix states, even
allowing unverified implicit guesses.

| Offset | Assignment | Mode | Bits |
|---:|---:|---|---:|
| 16 | 28 | Byte | 344 |
| 22 | Implicit UTF-8 | Hanzi | 174 |
| 22 | 29 | Byte | 241 |
| 22 | 29 | Hanzi | 226 |

The first row aligns with the strict cut. Each additional body bit can
pay for at most four strict bits by using declared Byte, at most one
opening per non-ASCII word and attaching ASCII to neighbors. Thus
X ≤ 344+4·209. In the implicit row the first dot uses a shared Hanzi
word. The UTF-8 guess cannot be followed by a declaration in this
grammar. The [implicit bound](IMPLICIT_PRICES.md) requires at least
566 bits.

Both remaining rows have the same unmatched bytes

    q = A1 C0 CF A7 A1 EC.

Use 226 as baseline. It can be achieved by UTF-8 for ط, shared
Hanzi for · and ordinary Hanzi on 29 for all nine remaining characters.
A continuing Byte segment on 29 instead spends a premium of at least
15. Any new mode header costs at least 12. A new assignment opening
including its data header costs at least 24.

## Charging the unknown continuation

In the expanded continuation let h count native cells and b non-ASCII
Byte scalars. Let t count bytes beyond one per such scalar and a count
ASCII characters. Let D be a lower bound for the new headers and
declarations of non-ASCII segments beyond the 226 baseline. It can
include the 15-bit premium for continuing Byte on 29. Account for any
ASCII-only segments separately. Reserve

    226 + D + 13h + 8(b+t) + min(8a, 14+ceil(10a/3), 13+ceil(11a/2)) ≤ 553.

The minimum covers all ASCII partitions. If any Numeric header is paid,
each data character costs at least 10/3 on average. Otherwise use the
Alphanumeric rate if that mode occurs and eight per remaining character.

Take a middle-optimal strict plan. Its remaining words consume the six
pending bytes plus as many bytes as the expanded continuation emits.
Set N = 22+2h+b+t+a and E = 6+h+t. Thus E is total strict excess over
one byte per remaining scalar. Let U be the remaining number of
two-byte strict words eligible as Hanzi or Kanji, K the Kanji count,
and d = E−U. Count at most one native type per such word, preferring
Kanji. In this catalogue a strict Kanji spelling has no other assignment.

**At least one d is necessary.** A step equates q y to x r, with x the
strict word, y the expanded word and r the new queue. At the first
alignment or crossing x contains y at a positive offset. The checker
verifies that every such pair costs d ≥ 1. An omitted UTF-8 identity
or ASCII scalar cannot shorten the queue.

Let j count successful greedy intersections of the strict assignment
masks after the cut, ignoring ASCII. The first cut starts with nine runs
and three eligible cells. By the [greedy copying argument](BOUND224.md)
and [two-width estimate](BRIDGE.md), the following tests are necessary.

    G = 392 + 40h + 32b + 8(t+a) − 24j ≥ 1457
    8N + 15(3+U) + 5a ≥ 4·1457 − 3·1728
    K ≤ floor((G−1457)/3) + j + a
    5U + 4K ≥ 449 + 48h + 40b + 8(t+a) − 32j − 1728
                  − max(0,8a−16−ceil(10a/3)).

For the first line, 8·22+24·9 = 392 charges all 22 known bytes and one
24-bit opening for each of the nine runs. The suffix charges then use
expanded byte lengths.

For the third line, a pure Kanji run in the greedy copy without attached
ASCII saves three bits per eligible word. Each affected run can lose at
most its number of joins plus one. If it contains a non-Kanji word its
eligible count is at most its joins. Otherwise the extra one requires
attached ASCII. No Kanji continues from the prefix.

For the last line, greedy runs minimize the number of assignment groups.
Each requires at least a declaration and a data segment. At middle
widths native mode can save at most five per Hanzi and nine per Kanji
against eight per byte and 32 per group. Indeed a native segment of
length n saves 2+3n or 6+3n respectively. The starting lower charge
is 8·22+32·9−5·3 = 449. The last maximum permits the largest possible
saving from standalone ASCII segments. Any such saving is bounded
by repricing all ASCII as Numeric at the middle widths.

## Why only one final single-byte assignment remains

Without a non-ASCII Byte singleton, each further body bit pays for at
most 40/13 strict bits. Even 327 bits cannot supply 1,457−392.
Any page offering such a singleton requires at least one new declared
group, so D ≥ 24. Enumerate the counts above, maximizing U and K
within their bounds. The checker retains 160 profiles at D = 24,
nine at D = 36 and none at D = 48. In particular, at most one
new assignment can occur.

No candidate can end on 20. Otherwise every Byte singleton is halfwidth,
either identical to its strict word or costing two d for a three-byte
strict spelling. At least b−t−d/2 are identities. They can be copied
on 20 in at most 1+t+d/2+h groups. Every internal boundary removed
must count toward j, giving b ≤ 1+2t+d+h+j. For D below 36 all native
words precede the single new segment, so h can be dropped. The
tests fail by at least eight words at D=24 and twelve at D=36.

Thus a fixed single-byte assignment C distinct from 20 follows the
words on 29. While the queue is positive every expanded word is high
and there can be no first ASCII rotation. If alignment is reached on
29 before the change, later ASCII could in principle interrupt those
words. This cannot happen here. All non-ASCII 29 emissions preserve
high bytes, and the [full inverse closure](SHORT_LABELS.md) to a first
alignment is E4 and D1. Neither is our initial queue. Crossing into
negative lead cannot return on 29 or C, since a return would require
a strict word that is a proper suffix of its 29 emission. The checker
also verifies these two facts directly.

If all 29 words are ordinary Hanzi-eligible, the prefix and these words
can be spelled by the displayed UTF-8, shared Hanzi and single ordinary
Hanzi run at no extra price. The C words can contain Byte ASCII.
Standalone ASCII beyond the final C run is permitted by the
[554-bit family theorem](FORWARD_M.md). An interior break in C would
require another header and hence D ≥ 36. All nine such profiles have
at most one ASCII character, which can instead be merged into C.
These cases require at least 554 bits.

A remaining candidate must include a non-Hanzi Byte word on 29.
Its continuing premium or extra header forces D ≥ 36. The t>0 rows
are exactly the following.

| h | b | t | j | a | K at most | 5U+4K at least | d at most |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 31 | 2 | 0 | 0 | 7 | 73 | 1 |
| 3 | 30 | 1 | 0 | 0 | 7 | 73 | 1 |
| 5 | 27 | 1 | 0 | 0 | 2 | 49 | 3 |

## A weighted circular calculation

Every non-ASCII 29 word has two bytes. Match four or six such words,
relaxing all order restrictions and requiring at least one and at most
t words unavailable in Hanzi mode. Each step checks the strict mask
against its predecessor because no join is allowed. The queue remains
positive throughout these few steps, and the first alignment must
spend one d on C. Reserve it. The four-word case produces 37 candidate
queues and the six-word case 344. Subtract the credit of each matched
strict word from the required credit in the table. Keep the smallest
remaining requirement for each queue.

On C, alignment must occur and all later words are identities. The
last shortening has x = q y with a one-byte q and earns zero credit,
verified on every page. Call such a q a root. At every earlier step x
is a prefix of the queue. Replace those one to three bytes by the single
byte y at the back. On a circle this contracts a consecutive interval.
Allow arbitrary rotations between contractions.

Propagate useful letters backward from the roots. A rule with a useful
output marks every input letter useful. Reject queues with any missing
letter. Each one-byte substitution has zero credit, so close those
substitutions transitively. For every substring and possible output
letter compute the largest credit in a contraction tree. A single leaf
has its unary closure with credit zero. Try all two-part and three-part
splits, combine outputs with their exact rules, add the rule's native
credit and apply unary closure again. In a real reduction to a single
root the ordered leaves of the contraction tree are a rotation of the
initial queue. Trying every rotation therefore gives an upper bound
even without enforcing the number of C steps, synchronization or joins.

| Page | Useful queues | Queues with a root tree | Minimum credit shortfall |
|---:|---:|---:|---:|
| 7 | 381 | 0 | — |
| 21 | 30 | 0 | — |
| 22 | 381 | 173 | 2 |
| 24 | 32 | 0 | — |

All other pages fail the useful-letter check. Every possible root tree
earns too little middle-width credit. This completes the exclusion.
