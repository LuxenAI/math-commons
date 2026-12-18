# Locating a dot in a mixed-byte queue

Work before the marked dot in the forward positive interval.
Assume a Byte group on 20 or 28 or a native Kanji group on 20
is active. Exactly 52 header bits remain, with four d, at most
36 Byte words, no joins and no ASCII. The pending queue q may
include low bytes.

Only the current label, then shared Hanzi S and one final
assignment can remain. The same argument as in
[ZERO35.md](ZERO35.md) forces zero d through and including
the dot. For a mixed queue, the extra dot spelling A1 50 also
costs one d. Replacing the two-byte spelling by B7 in both
the base word and the incoming queue leaves the
same residual, since neither spelling can borrow from the
output A1 A4. The resulting suffix needs at least 37 Byte
words by [NOJOIN38.md](NOJOIN38.md). That suffix bound allows
an arbitrary positive queue at the dot.

The dot must therefore use B7. A zero-d S step can introduce
a missing B7 only from 81 74 or 82 56, in hexadecimal. These
two pairs both end in a low byte, so neither can form across
an S output boundary. They cannot borrow from their own high
output. Thus at least one of **B7, 81 74, 82 56** occurs at
entry to S.

If q does not already contain one of those strings, an earlier
step of the active label must output one in full. All outputs
begin high, precluding any new pair across a boundary. Zero-d
singletons on 20 are identities and cannot introduce B7.
The catalogue gives 60 possible base inputs on 20 and 285
on 28 to introduce any of these strings. Each is two bytes.

Let m be the remaining excess Byte allowance on a Byte label,
or the remaining native cells minus one for the dot on Kanji.
At most m double-byte outputs can precede and include this
step. The intervening halfwidth identities on 20 cannot be
consecutive since they share a base assignment. Thus at most
m of them can occur before that step. The number of matched
base bytes through this output is at most L = 3m on Byte 20,
or L = 2m on Byte 28 and Kanji. Whenever the queue has at
least L bytes, an eligible base pair must occur among its
first L bytes. This test is necessary only.

## When UTF-8 must lead straight to S

For a forward pattern with 100 retained header bits, suppose
only the initial UTF-8 label has opened. There are at most three
remaining d, at most four ASCII steps and at most one join. If
no joins remain assume fewer than 38 Byte words remain. With
one join assume fewer than 37.

Any other label before S would take at least 24 bits. The S
opening takes another 28. Its last 24 bits require the
[direct singleton exit](LAST_GROUP.md). The [three-d
bound with rotations](ROTATED38.md) excludes exactly these
word counts. Thus the label following UTF-8 must be S.
Use the [existing parser](PREFIX_PRICE.md) on the known
prefix before the mark with one d reserved. This is necessary
since every forward terminal, including a strict crossing,
requires a positive d. The parser includes the possible
three-byte UTF-8 inputs with two spare d.

After the cited prerequisites run `python3 find35.py`. The
[replay](out/replay-find35.txt) checks the possible dot spellings
and all 345 two-byte sources against both the scalar mappings
and the traversal catalogue. Use `-DQR_FIND35` with `-DQR_ONE`
and `-DQR_ROTATED38` for both tests.
