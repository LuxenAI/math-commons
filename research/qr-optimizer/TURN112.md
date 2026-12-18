# A forced crossing and its exact price

Use the [strict and expanded Model 2 grammars](README.md) with
identical Unicode text, raw bytes and error correction within
each comparison. Consider the [interval around a middle
dot](NARROW_L.md) in shared Hanzi S, scanned backwards. Charge
the [retained openings](SHORT_LABELS.md) at narrow widths to
classify it. Include both boundary steps. Suppose

* The retained openings total 112 bits. UTF-8 F starts the reverse
  interval, but another non-ASCII label intervenes before S.
* The strict spelling uses at most three d and at most two joins
  on this interval. Each strict word costs its length minus one
  in d, less one for an eligible native pair. Count joins by
  [greedy mask intersection](NOJOIN38.md) after deleting ASCII.

**The minimum complete expanded price is 789, 839 or 841 bits**
at narrow, middle or wide count widths respectively. The same
73-scalar, 79-byte input attains all three. The strict spelling
first leads the expanded spelling, then falls behind by exactly
one byte, BD. This change of direction is forced. It takes at
least two joins. No choice of interval length saves a join.

These bounds concern expanded spellings with the stated interval.
They do not apply to every input. Historical priority is unverified.

## The segment order

Use the [112-bit label test](ENDPOINTS.md#reserving-enough-for-the-last-assignment-at-112)
and [the unmarked ending](DIRECT31.md). In scan order the only
surviving shape is F D S C U. A single C after S without U needs
at least five d. An ending entirely on Shift JIS cannot consume
the marked pair with three d. A multibyte assignment immediately
before U fails the [unmarked closure](short_labels.py).
Consequently D must spend exactly 24 opening bits. It may be Byte
on a declared single-byte assignment, 20, 28 or 29, or Kanji on
20. Read in **physical order** from U through F.

U emits C3 against strict C3 83, leaving 83. It spends one d.
For each possible C assignment, keep the residual q of strict
bytes, its current assignment mask, spent d and joins. For a
high byte remove the first byte as the C letter and append each
legal strict spelling. Charge one join for a nonempty intersection
with the previous mask and keep that intersection. Otherwise use
the new mask. This gives the same count in either direction by
the [greedy proof](NOJOIN38.md). A low byte may rotate to the end
for free. It leaves the mask alone.

Use the [intact-pair distance](DIRECT31.md) with no word charge.
Every possible endpoint at C must still contain A1 A4. At the
end of the search only assignment 22 gets beyond the initial
state with a possible descendant. Of its 90,218 states, 18,800
contain the marked pair. All have exhausted the three d.

## Through S, D and F

For each label enumerate the remaining zero-d choices from
[the word catalogue](larger.py). With strict x and expanded y
continue when q x = y r and r is nonempty. At S require A1 A4 to
remain intact until consuming a marked dot. After consuming the
dot allow any further shared words. There are 3,941 reachable
states at which S may end. For each D require a nonempty run.
Ignore ASCII costs and allow low rotations even inside native runs.
On a single-byte D discard queues with a low byte. No further
non-ASCII expanded word on D or F can consume that byte, and
rotation preserves it.

At F require an initial UTF-8 lead C2 through EF. Only two- and
three-byte expanded words can have a strict spelling at zero d.
A missing UTF-8 identity would spend at least one d. Retain every
possible next word, including the possibility that q is shorter
than y. Accept a nonpositive lead if y starts with q x. Equality
means alignment. A proper prefix leaves an expanded lead.

The [checker](turn112.py) keeps the lowest data cost at each state
within each phase and exhausts its priority queue. There is no
preset word count or residual-length cutoff. C and single-byte D
can increase the residual length. Finite saturation is verified
by enumeration. With no D the 3,941 states permit no terminal
through F, also excluding this 88-bit shape under the same d and
join limits.

Exactly one D assignment admits a terminal, Byte on **4**.
Its 467,926 states lead only to a crossing leaving BD with two
joins. The least cost through that crossing is 709 bits. The
label prices at narrow widths include 112 opening bits. Five
mode headers and four declarations cost 146 or 148 at the other
widths. The corresponding minima through the crossing are 743
and 745 bits.

## How much it costs to recover one byte

Now the expanded side leads. Start with q = BD and open Byte
on 26. Solve q y = x r until alignment or the next crossing.
Allow any declared label. Permit free ASCII rotations while
retaining the last non-ASCII label. Skipping ASCII may save
openings and cannot increase the charge. The complete catalogue
supplies every nonidentity. An additional UTF-8 identity can only
rotate a whole valid scalar already at the front of q, since a
proper nonempty suffix cannot begin with its own lead byte.

Search by the extra price, including each change of assignment
and mode. No non-ASCII step costs less than eight bits. On 26
and 28 the catalogue verifies that no strict word can finish
or cross. Leaving either requires at least 32 more bits. Stop
at the cost of the example below. The search allows every exit
even if a subsequent completion of a crossing would be impossible.

| Count widths | States | Least additional bits | Total |
|---|---:|---:|---:|
| Versions 1–9 | 4,104 | 80 | **789** |
| Versions 10–26 | 11,595 | 96 | **839** |
| Versions 27–40 | 11,190 | 96 | **841** |

All minimum offers align. For example, use assignment 7 for Ѕ
then 15 for Ą, Ā and a nonbreaking space. The successive strict
words BD, A5, C0 and C2 A0 consume the original BD followed by
the four newly emitted bytes A5 C0 C2 A0.

## Complete input and reproduction

The example has one U word, 32 C words, one shared dot, 31 D
words, four UTF-8 words and the four-word ending. The last UTF-8
word is EF BD BD against BD from a strict lead EF. The [plan](out/turn112/L-expanded.txt)
contains the Unicode text, raw bytes and every segment.
[Disjoint cuts](cuts.py) independently give all six prices,
including the strict 2,333, 2,890 and 2,894. Both pinned readers
verify every PNG with the specified correction level.

| Level | Strict | Expanded |
|---|---:|---:|
| L | [12](out/turn112/L-strict.png) | [5](out/turn112/L-expanded.png) |
| M | [14](out/turn112/M-strict.png) | [6](out/turn112/M-expanded.png) |
| Q | [17](out/turn112/Q-strict.png) | [8](out/turn112/Q-expanded.png) |
| H | [20](out/turn112/H-strict.png) | [9](out/turn112/H-expanded.png) |

Run `python3 turn112.py` after [setup](README.md) for the
[replay](out/replay-turn112.txt). With `QR_TURN112` set to the
tested price below 789, the reverse 112-bit search at three d
and up to two joins may require F immediately followed by S.
In row 245 of 451-Q the reverse visits fall from 28,388 to 67.
Run `python3 expanded_prices.py --case Q 451 --tight --rows 245 245`.
