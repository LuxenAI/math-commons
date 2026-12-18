# Hanzi intervals with 112 or 116 header bits

Consider the retained positive interval around the middle dot, with
labels and prices from [SHORT_LABELS.md](SHORT_LABELS.md). Suppose
every non-ASCII Byte word in the interval is a singleton. **A retained
header cost of 112 is impossible.** At 116, suppose further that there
are at most 24 native cells and fewer than 87 non-ASCII Byte words.
The interval is then impossible in either of these cases.

* At most two units of base excess d are available.
* At most three d and two saved openings u are available, with no ASCII.

These are upper bounds on the retained counts. They apply separately
to full intervals and to branches where exterior headers or words
were omitted. They require neither a particular number of Kanji cells
nor exact counts outside the interval.

## Possible labels

Write H and S for ordinary and shared Hanzi, K and B for Kanji and
Byte on assignment 20, and C for any declared single-byte assignment.
A reverse start would require a longer expanded Byte word on 26.
A trailing unmarked Latin-1 segment in reverse therefore cannot help.
Forward, the first label is H or S. A start in S leaves AE or B1.
Neither high byte admits another S word or an ASCII rotation, so
that initial S cannot contain the dot.

The checker enumerates label changes, including a change of assignment
between two C labels. Each opening costs 12 bits for its declaration
when the assignment changes, plus 16 for Hanzi or 12 for other modes.

## The 112-bit case

Every Hanzi opening costs 28 bits since Byte on 29 would require a
multibyte word. The number of Hanzi openings is 1 modulo 3 and must
be at least two. Four fill the budget. The only layout that can end
is SHSH, with the dot in the second S. The dot leaves A1 A4 at the
back of the queue. No S word can consume that pair together, and
none starts with A4. Thus the final H must receive a queue with A4.

The H terminal leaves only E4 when read backwards. Undo each H
step by matching q+y=x+r for a known residual r. The full set of
possible incoming queues is E4 and D1 in hexadecimal. Both end in
a high byte, so no ASCII rotation can precede them. Neither contains
A4. This proof is independent of the number of native cells and d.

## The 116-bit case

Every surviving sequence has two Hanzi groups and only one possible
group containing the dot. An exit from that S solely on assignment 20
is excluded by [LAST_GROUP.md](LAST_GROUP.md) through three d. The
same proof excludes strict crossings on a direct C exit. By
[ROUND_PRICE.md](ROUND_PRICE.md) such a C needs at least three d
with fewer than 87 non-ASCII words, even with ASCII rotations.

The remaining strings are HSBKC, HSKBC and HSCKB. With three d, also
allow HBKSC, HKBSC, SBKSC and SKBSC.

## Two prefix checks

In the first three strings, every terminal word spends at least one d.
The initial H followed by S must reach the dot with at most two d.
All emitted bytes through S are high, so no ASCII rotation is possible.

In the other four strings, C consumes the entire three-d allowance.
Every B word before the dot then has identical base and expanded bytes,
each in A1 through DF. If the B block has length n, it saves at least
n−1 openings since assignment 20 covers the whole block. Thus it has
at most three words. In scan order these are rotations by one byte.
The checker admits the initial residuals of H and S and allows H
continuations from either start. It tests both orders of B and K,
keeping every zero-d Kanji spelling. There is no ASCII in this case.

For each search extend a nonempty residual q by q+y=x+r, requiring
r nonempty. The base word x either fits in q or takes one byte from
the new native pair y. Breadth-first traversal retains the least d at
each residual and phase. An earlier visit at no greater cost permits
every continuation of the later one.

With n native cells left, at most 2n base bytes can be consumed by
them, plus one if at least two d remain, since a three-byte word costs
two d. Add three bytes if B is still available. In both searches the
base dot word must contain B7. Its other spelling A1 50 needs a low
byte and positive d, a combination excluded in both searches. When q
already fills the consumption bound and its accessible prefix lacks
B7, no new byte can reach the dot in time.

Run `python3 -B hs_price.py` after the earlier checks. The searches
reach 122,222 and 636,904 distinct residual and phase pairs respectively.
Neither reaches the dot. The C++ interval replay uses this exclusion
with `-DQR_HS`.

## Application at 10-M

With the [same fixed text and bytes](VERSIONS.md), the lower bound
for the expanded price across all version 10-M inputs rises from
538 to **539 bits**. The [554-bit input](VER10.md) leaves a gap of 15.
At 538, slack is 1,290 and the maximum retained s is 1,266. The
[earlier arithmetic](H350.md) still applies. There are 6,582 profiles,
666 retained patterns checked in both directions and 120 GB tests.

One slow pattern has 116 header bits, at most 14 native cells, at
most 30 non-ASCII Byte words with no excess bytes, and d at most two.
The prefix check above rules it out in both directions. The other
patterns passed the earlier search without using this shortcut.
Run `python3 expanded_prices.py` after the earlier checks. The private
checkpoint also includes `out/replay-M538.txt`.

## At most one excess byte at 116

In forward order suppose the retained interval has 116 header
bits, at most 24 native cells, fewer than 87 Byte words, at most
one excess Byte byte and at most one d. Every terminal consumes a
d and must be on C, as checked in [short_labels.py](short_labels.py).
The last two labels cannot be S C since that alone needs at least
three d. Each F, G or T opening requires at least one excess Byte
byte. Filtering the forward layouts by those conditions leaves

    GHSBC  GHSCC  GHSKC  HGSBC  HGSCC  HGSKC  HSBKC  HSKBC.

The entire prefix through the marked S is therefore on assignments
29 and 30 and spends no d. On 29 it uses ordinary Hanzi and at
most one G, a Byte word on that page. Its possible initial
residuals A6, AE and B1 are the same for both modes. All emitted
bytes are high, so an ASCII rotation cannot intervene.

Repeat the H to S traversal with at most 25 total words, permitting
one G anywhere before S. Charge one for G and zero for H and S,
allowing an initial G to be charged zero. Keep the lowest charge
at each residual and phase. Every base word now has length at
most two, and the base dot can only be B7. The same distance
test applies with two bytes per remaining word. The relaxed
search checks 183,394 keys without reaching a dot.

For the 654-L case h=18, at least 14 retained cells, b=37, t=1,
u≤2, d≤1, k≤4 and no ASCII, the direct forward search needed
233,072,189 visits. This test rules it out immediately. Reverse
is checked separately in 15,336 visits. Run `python3 short_labels.py`
and `python3 hs_price.py` after the [setup](README.md).

## Four layouts at 120

At retained header cost **120**, zero excess Byte bytes and at
most 24 native cells, every surviving interval requires **at least
five d**. Reverse would have to start with a multibyte UTF-8 word.
Forward, the [label enumeration](short_labels.py) gives exactly

    HSBKH  HSKBH  HSHKB  SHSKB.

Here a suffix confined to 29 has already been ruled out whenever
it follows S directly. The marker occurs in the first or only S
except in SHSKB. There it must be in the second S since an opening
S cannot continue within S. In each layout the prefix through the
mark is covered by the earlier H to S search. In SHSKB it begins
with the single opening S word whose residual AE or B1 was already
included in that search. No low byte is available to rotate.

Neither possible terminal, B or H, is a declared single-byte page.
The forward catalogue checks that a terminal always costs at least
one d, and that a terminal costing one must be on such a page.
Thus at least two d are needed at the end, including at a crossing.
If the whole interval used at most four, the prefix could spend
at most two. The 122,222-key search excludes this.

At the 542-M test, forward cases with 14 native cells, no excess
Byte bytes, 28 Byte words and two d, then 29 Byte words and two d,
used 1,202,763 and 23,181,172 visits with the earlier traversal.
The new rule excludes both immediately. The first has two ASCII
characters and no joins, the second has one join and one ASCII.
Run `python3 short_labels.py` and `python3 hs_price.py` to check
the layout and prefix parts separately.

## Eighteen words on 29 and 30

At zero d, a forward interval cannot reach the exceptional dot
within **18** non-ASCII words if every expanded word through the
dot is first on 29 (ordinary Hanzi or Byte) and then in S. This
allows any interleaving of Byte and Hanzi on 29 before S. The
number of joins is unrestricted.

Use `python3 hs_price.py` to replay this assertion. The initial
word leaves one of A6, AE or B1. These are also all possible
one-byte departures on 29 in Byte. No proper crossing is possible
at entry since y has length two. All expanded words are high, so
a first ASCII rotation is impossible. Every base word x has
length at most two when d=0. For each queue q append the expanded
pair y and remove x from the front, also allowing x to extend by
one byte into y. Switch from 29 to S at any step.

The dot needs the base byte B7. With w words left, at most 2w
bytes can be consumed. If q already has that length, B7 must occur
among its first 2w bytes. Keep each queue and phase at its earliest
depth, since all later occurrences have fewer remaining steps.
The traversal checks **179,200** distinct keys and reaches no dot.

In particular, suppose the retained header price is 92, there are
at most three d, fewer than 87 non-ASCII Byte words and h+t ≤ 18.
Reverse order has no layout. The [forward labels](SHORT_LABELS.md)
and the [Shift JIS bound](SHIFT_EXIT.md) leave only G H S C or
H G S C. The final page needs at least three d by the
[ordered passes](ROUND_PRICE.md). This leaves zero d through S.
Each G word adds one excess Byte byte, so h+t bounds all words
through the dot. The 443-Q case with at most three native cells,
27 Byte words, twelve excess bytes and no joins is excluded this
way. The replay flag is `-DQR_FREE_G`.

## Allowing every ASCII rotation at 116

The three-d result above also holds **with arbitrary ASCII**. Keep
the hypotheses t = 0, at most 24 native cells, fewer than 87
non-ASCII Byte words and at most two saved openings. The only new
issue is the prefix ending in B K or K B before the marked S.
Three d are still needed after that S. At zero d each B word is
an unchanged halfwidth character. ASCII can join that Byte run.
Hence all B words in the block still give at least their count
minus one saved opening in the base copy, so there are at most
three of them.

An ASCII step moves the first pending byte to the back and
requires that byte to be below 128. Before a native word, try
every rotation of this form. A complete turn repeats the queue.
Before a B word only the first high byte can be consumed, so
there is at most one usable rotation. This also handles rotations
between consecutive B words. Deleting all low bytes from the
queue leaves the same high bytes in the same order after every
ASCII step.

At zero d the base spelling of the dot is B7. With w remaining
native words and at most b remaining B words, the prefix through
the dot can consume at most 2w+b high bytes. If the queue already
contains that many high bytes, B7 must occur among the first
2w+b of them. Use b = 3 while the B block is still available
and zero otherwise. This test applies even to a queue with many
low bytes. Bounding the *total* queue length in this test would
impose an unwarranted restriction on the rotations.

Run `python3 hs_price.py` for the extended search. It checks
1,542,459 queue and phase pairs and reaches no dot. With
`-DQR_ASCII_BK` the 11th pattern at 656-L, with 17 to 20 native
cells, 34 Byte words, one join, three d, seven Kanji and one
ASCII scalar, is excluded before any search. Previously it needed
120,629,316 forward visits. See `out/replay-ascii-bk.txt`.
