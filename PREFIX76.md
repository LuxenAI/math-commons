# Counting single-byte words in reverse intervals

Fix a positive interval of the [declared pressure search](NARROW_L.md)
read from right to left. It retains exactly 76 header bits including
declarations. Denote by h a lower bound on its retained native cells,
by b an upper bound on its non-ASCII Byte words and by t an upper bound
on their total excess above one byte each. One of these is necessary.

* b ≥ 40.
* t ≥ D+1 and b ≥ 26 + ⌈(D+1)/2⌉.
* t ≥ D+2 and b ≥ 17 + ⌈(D+2)/2⌉.

Here **D = h + ⌊h/2⌋**. Each disjoint pair of S words reduces
the available growth by at least one in the overflow case.

For example h=10, b=19, t=10 is impossible regardless of how many d
or saved openings are available. The checks use the same text, raw
payload and correction level on both sides. Exterior ASCII is allowed.
These are necessary conditions, without any claim that equality can
occur on real inputs.

## An unmatched prefix

In scan order the only possible labels are F S C, with F UTF-8,
S shared Hanzi containing the dot and C a single declared byte page.
This follows from the [start and last group tests](LAST_GROUP.md).
In particular the non-C exits fail by closure, and a strict terminal
crossing is impossible on C. All expanded bytes are high. The initial
lead consists of high bytes, so no ASCII rotation can ever be the
first in this interval. A low base byte is impossible as well.

Let n ≥ h be the actual count of retained S cells and let e be the
length of the unmatched expanded queue when C starts in reverse.
In physical order this queue is a prefix of S followed by F. It can
start in reverse even within a word, since already matched bytes can
end in its interior. All its letters after the intact reversed mark
A4 A1 are complete reversed S cells by [the marked pair](PAIR_L.md).
If f counts the retained UTF-8 scalars, then

    e ≤ n + min(t, 2f).

An S word can add at most one byte to the queue. Every F word can add
at most its excess and at most two bytes. The latter follows from
the catalogue for words with alternatives. Four-byte words have only
their UTF-8 identity and grow the queue by zero. The same inequalities
hold at a crossing start, which leaves fewer bytes unmatched.

## Counting the final C words

Assume b < 40 and use the [synchronized passes](ROUND_PRICE.md).
The [verifier](prefix76.py) filters the reversible C rules to high
bytes and checks the two-mark distances. Only pages 7, 21, 22 and
23 can work. Testing through 50 C words suffices under this assumption.

If e ≤ 2n, everything fits within S. Allow a partial pair then
any Hanzi pairs before the mark in scan order. These are exactly
the relaxed [contained queues](REVERSE_HANZI.md). The relaxed minimum
is 39 C words. A nonempty F adds at least one more, contradicting b < 40.

Otherwise, e ≥ 2n+1. In scan order the overflow consists of a reversed
prefix of UTF-8, then whole reversed S cells through the mark and
beyond it. Permit the UTF-8 prefix to be empty, to begin with a
partial word in scan order and to use the same relaxed byte ranges as
in [the four-segment proof](REVERSE_HANZI.md). Unlike that proof the
mark can follow UTF-8 immediately. Require every intervening cell to
be shared. The two-copy pass recurrence gives these counts.

| C assignment | Contained | Overflow |
|---|---:|---:|
| 7 | >50 | 26 |
| 21 | 45 | 45 |
| 22 | >50 | 17 |
| 23 | 39 | 37 |

## A pair of continuation bytes

Suppose e > 2n. In physical order the base spelling of S starts
e bytes after the start of expanded S. It lies entirely in expanded
F. In fact, write X and Y for the base and expanded spellings of
the retained S F. Then Y consists of the e pending bytes, X, and
possibly a trailing fragment at a strict crossing inside the last F
word. This follows by concatenating the queue identities backwards.

Each singleton base spelling of an S word is one of the bytes
91, 92, 93, 94, A1, A2, A8, B4, B5, B7 and FF in hexadecimal.
FF cannot appear in F. All others are UTF-8 continuation bytes.
Split the n base S words into disjoint adjacent pairs, dropping the
last if needed. Each pair makes one of these contributions.

* If either base word is multibyte, the S pair grows the queue by
  at most one byte in place of two.
* Two singletons lie inside a single expanded F word of length
  three or four. No three-byte UTF-8 spelling with a one-byte
  base alternative ends in two of the listed bytes. This is a
  finite [table check](prefix76.py). A four-byte scalar has only
  its identity under the grammar. In either case that F word
  grows the queue by at most one byte, and by at least one less
  than its expanded length minus one.

Distinct pairs of singletons charge distinct F words since one word
has at most three continuation bytes. The S and F charges concern
different scalars. Hence even allowing strict crossings,

    e ≤ n + min(t, 2f) − ⌊n/2⌋.

Except on page 22 we need 26 C words or more. From e ≥ 2n+1,
both t and 2f are at least D+1. Page 22 preserves an A0 from its
terminal through all of C. That byte cannot occur in S or as the
first physical UTF-8 byte. Thus e ≥ 2n+2, requiring t and 2f to be
at least D+2. Adding the respective counts proves the alternatives.

At h=7, b=22, t=12 the old count allowed 17 words on 22 and five
UTF-8 words. The pair charge forces at least six UTF-8 words there.
At h=10, b=25 and t=14 even page 22 requires t≥17. These examples
are tests of the inequalities. No claim of sharpness is made.

Run `python3 prefix76.py` after the checks in [README.md](README.md).
The interval search uses `-DQR_PREFIX76`. It also applies the
[reverse 88-bit rule](SHORT_LABELS.md) through d = 15 with
`-DQR_REVERSE88`. Only F S C and unmarked Latin-1 can remain in
that case. Keep the minimum retained S count, reserve three d for
the exit, and restrict C to the four possible pages.

## At least fourteen words with the unmarked terminal

With no joins and at most four d, the [longer search](TERMINAL83.md)
raises this to 71 C words plus the terminal, at least 693 bits overall.

In this reverse 88-bit layout, U ends by consuming expanded C3
against base 83 C3 in scan order. The remaining 83 must have been
supplied by C. No U word can have supplied it. There is no first
ASCII rotation since F, S, C and U all emit high non-ASCII words.
Thus **exactly one U word** is retained, costing one d. In the
[synchronized passes](ROUND_PRICE.md) replace the ordinary terminal
roots by that single 83. Keep only C productions, permitting every
positive rewrite before U. Charge the terminal one word and one d.
The same two languages cover the queue when C starts.

| C page | Contained | Overflow | Contained with d≤3 | Overflow with d≤3 |
|---|---:|---:|---:|---:|
| 7 | — | — | — | — |
| 21 | — | — | — | — |
| 22 | 14 | 14 | 23 | 23 |
| 23 | 39 | 37 | — | — |

The entries are minimum C plus U counts in the relaxation through
45 words. A dash means there is no such path through 45. Consequently
all solutions need at least 14 words, and those with fewer than 23
need at least four d. Neither consequence assumes a global limit
of 45, since a counterexample to either would be shorter than 23.

The search reserves those counts before leaving S. When the
long-word parser is enabled it can also test the pending UTF-8
bytes against F followed by S through the dot with at most five
remaining d. In reverse a partial UTF-8 word starts with trails,
and a full word ends with its lead. Every longer base word is a
UTF-8 identity on F or a three-byte spelling on S. Ignoring the
actual scalar for the latter allows more paths. One d or less still
uses the original short-word test.

With R=88, three to five retained S cells, at most 24 Byte words,
12 excess Byte bytes, zero joins, d≤5, k≤2 and no ASCII, the
reverse search went from 65,264,408 visits to 929,073. Run
`python3 prefix76.py` to check the table. The benchmark is the
1,096th retained pattern at 441-Q.
