# Exactly how long must the last single-byte segment be?

**With at most two units of non-native excess, a direct forward
exit from shared Hanzi needs at least 87 non-ASCII singleton words.**
That costs 696 data bits before any headers. The earlier
[adjacent-pair bound](PAIR_L.md) gave 36. A complete two-reader
symbol attains 87. The proof tracks the order in which the entire
pending byte string changes.

## Scope and exact tradeoff

Use the [paired encoder and reader contract](README.md) on QR Model 2.
The two spellings of a scalar have base bytes x and expanded bytes y.
Keep a nonempty queue q of unmatched expanded bytes, with q+y=x+r
and next queue r. At the exceptional middle dot in shared Hanzi S,
the expanded spelling is ahead. Continue forward in S and then on
one fixed declared single-byte assignment C until exact alignment.
Allow ASCII rotations. A crossing to a negative lag is outside this
claim. In particular it cannot recover if only singletons remain.

Charge d on C as in [PRESSURE.md](PRESSURE.md). Each non-ASCII
base word costs its length minus one, less one more if the word
is eligible for either native mode. ASCII costs zero. Let m count
non-ASCII C words and a count all ASCII rotations after the dot
until alignment, including any between shared Hanzi cells.

| Upper limit on d in C | Minimum m | Minimum m+a | Minimum Byte data bits when a = 0 |
|---|---:|---:|---:|
| 0 or 1 | impossible | impossible | impossible |
| 2 | **87** | **87** | **696** |
| 3 | 10 | 15 | 120 |
| 4 | 10 | 10 | 80 |
| 5 or more | 9 | 9 | 72 |

These are local minima over the possible incoming queues, with
suffix text free to vary. Incoming bytes must be matched. Only
the first attainable row needs a complete text to demonstrate
its application here. The same minima hold when the cap includes
the S words from the dot, since our examples use zero d on those
words.

## Allowed queues on entering C

Write the dot's bytes as A1 A4. Both survive the dot itself.
No S word can consume them together and no S base word starts
with A4. [The catalogue check](pair_l.py) verifies these facts.
Thus one of two forms is necessary.

* An arbitrary prefix, the intact dot, then a sequence of complete
  shared Hanzi pairs or single ASCII bytes.
* A4 first, then a sequence of complete shared Hanzi pairs or ASCII
  bytes, ending with the S word that consumed A1. Its last byte
  must be A1, AE, B1 or C1. A4 now blocks all further S and ASCII
  steps.

The checker accepts a superset. In particular it allows C1 for
free. A finite automaton recognizes each form with seven states.
All low bytes can be identified with a single symbol, since the
only allowed low output on C is a matching ASCII rotation.
The two-mark check with d alone leaves just four possible C pages,
7, 21, 22 and 23. The filter here
allows each S predecessor for free, so the cap may be placed on C alone.

## A complete pass through the queue

C outputs one byte per scalar. The alignment step has x = q+y.
The surviving pages have only two-byte terminal x, so reversing
that step starts with one high byte. Reversing an interior step
removes y from the **right** and prepends x on the left. Each
full pass replaces all the old letters, right to left, exactly
once. The new blocks are in the original left-to-right order.

Stop after any number n of full passes and part of one more.
Just before the partial pass, write the queue U V, where V is
the suffix that will be processed. Just after it the queue is
W U, with W the concatenated replacements for V. The case of
processing every letter is already covered by the next full
pass with V empty.

To check W U, use two copies of the same automaton. Read U on the
left copy. After its final letter, jump from an accepting state to
the start on the right copy. Read W there. A path from i on the
left to i on the right exists precisely when W takes the start
to i and U takes i to acceptance. This enforces the rotation and
prevents a partial pass from cutting inside a replacement.

## Minimum-cost recurrence

For each possible letter and n keep a matrix indexed by the two
endpoint states and d spent. Entries are the fewest charged words.
Use addition of costs and convolution in d to concatenate matrices,
taking minima over intermediate states. For n = 0 a letter may
remain untouched on the left, optionally followed by the jump,
or be replaced once on the right. A replacement charges its C word
and d. For n+1 take the minimum over every reverse rule y → x
of the ordered product of the n matrices for all letters of x,
plus the cost of the rule. Every sequence of full passes induces
exactly this ordered tree of substitutions. Conversely the tree
can be executed one level at a time from right to left.

For the m+a bound also charge ASCII steps on C and the ASCII
letters read in the automaton after the dot. Such letters were
appended before entering C. None of them can have been consumed
while A4 is still pending. This counts each charged ASCII step once.

Inspect the rotated paths for each terminal root and add the
alignment word's cost. Every non-ASCII letter has at least one
high byte in its replacement. Thus each full pass costs at least
one even when ASCII is free. For an answer of at most K, at most
K−1 full passes need checking. Nonnegative costs justify discarding
larger entries. The unbounded-d calculation drops the d coordinate.

## Independent attainment check

Run `python3 round_price.py` and `python3 round_witness.py`. The
second program uses direct forward byte matching on explicit text
and payload, independent of the matrices. It checks these queues,
all on assignment 22. The last column counts m+a.

| d | Bytes at entry to C | m | Total |
|---|---|---:|---:|
| 2 | A4 A1 A1 A1 B1 | 87 | 87 |
| 3 | 7D A7 A1 A4 | 10 | 15 |
| 3 | 8B A7 A1 A4 | 15 | 15 |
| 4 | A7 A7 A1 A4 | 10 | 10 |
| 5 | A7 A1 A4 A1 B1 | 9 | 9 |

For the first row the prescribed spellings use **2,904 bits at
12-L and 1,012 bits at 6-L**. Optimizing the same complete input
independently gives **2,340 bits at 11-L and 937 bits at 6-L**,
a change from 61×61 to 41×41. Both tests keep identical text,
concatenated payload bytes and level L. Both readers recover the
text and level. The C++ reader also verifies all bytes. See
`out/round/` for the four images. Only the prescribed spellings
are used to prove attainability under the local d cap.

This derivation makes no priority claim. The [software comparison](PRIOR.md)
covers a limited sample and cannot establish absence from earlier research.
