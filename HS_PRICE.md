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
