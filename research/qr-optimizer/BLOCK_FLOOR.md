# Five essential declarations for a change of scalar boundaries

Use a successful [declared plan](paired.py) with common text, payload and
correction level in the [pinned readers](JOINT_FLOOR.md). Use its
one-scalar JS words, including the entire native Hanzi table. C++ reads
the raw blocks between declarations. Require that the raw end of some
scalar in JS differs from the raw end of that same scalar in C++.

**At least five declaration blocks must contain native data or
a packed mode that changes the C++ reading.** At least two distinct
blocks before the last of these contain Hanzi. The terminal change
uses three consecutive native words on 26, either 豈比亥 or 姣比亥.

This result counts declarations in time. The same assignment may
reappear. Call a block essential if it contains a native cell or
uses packed data on 25. Other blocks copy individual words and cannot
introduce a new pending character. A packed-only essential block
requires at least two packed characters, since 25 has no Byte words
and UTF-16BE consumes pairs of bytes.

Run `PYTHONPATH=.deps:. python3 -B block_floor.py` for the
[checks](block_floor.py) and [recorded output](out/replay-block-floor.txt).
The argument concerns the stated reader model. Historical priority
has not been established.

## No negative completed lead

At a JS word boundary define the lead as the number of C++ scalars
**completed** by that raw position minus the number of JS scalars.
A C++ prefix of an unfinished character counts as zero.

A negative lead could never return to zero. Indeed, JS words of
length greater than two are Byte on 26. Their leading byte cannot
continue an unfinished C++ character and they produce one scalar.
Any move from negative to nonnegative must therefore be a move
from −1 to 0 on a two-byte JS word yielding two complete C++
scalars. Its **second byte alone** must decode as the current JS
scalar by equality of the final strings. The checker rules this out
for every native word on every effective assignment, including all
two-byte Shift JIS Byte words. On 28, 29 and 30 a native high lead
cannot stand alone. All Byte words there are aligned and packed
words are ASCII, so the decoder always finishes each word. On 26
a Byte unit is canonical UTF-8 and cannot start at a continuation.
The other assignments do not allow problematic two-byte Byte words.
As the final lead is zero, it is always nonnegative.

Take an interval between two simultaneous raw and scalar alignments,
with at least one differing scalar end and no simultaneous alignment
inside. At every interior JS boundary without an unfinished C++
prefix the lead must be positive. The queue of C++ characters already
completed beyond JS then supplies the next JS scalar.

## First and last words

At the first difference C++ must consume fewer bytes for that
scalar. The only possibility is a native JS word whose first byte
alone gives its character. The three possibilities are

| Assignment | JS | C++ | Bytes |
|---:|---|---|---|
| 21 | ˇ | ˇ¦ | A1A6 |
| 9 | ‘ | ‘® | A1AE |
| 15 | ” | ”± | A1B1 |

All three are Hanzi. An implicit leading ASCII run cannot start a
difference. The pending ¦ and ® have neither a native option nor
a packed option. Any Byte spelling merely reproduces the character,
so these two starts cannot finish. Only assignment 15 remains.

At the last difference C++ must consume a longer word ending in the
corresponding JS bytes. A final shifted Shift JIS pair cannot equal
the single-byte JS character at its end, checked directly. Packed
ASCII on 25 would need a preceding zero byte, absent from the data.
Supplementary JS scalars have only their canonical UTF-8 spellings,
which already produce the same supplementary scalars in C++. Total
counts exclude any other C++ supplementary outputs. This rules out
an extra UTF-16 surrogate pair or four-byte UTF-8 scalar. The only
remaining possibility is a three-byte UTF-8 scalar ending with a
native JS word. The checker finds only 亥 with E4 BA A5 and BA A5.

The preceding JS word must be native on 26 since its last byte is
E4, which cannot end a UTF-8 Byte unit or a packed character.
Its first byte must end the UTF-8 encoding of that same JS scalar.
Only 比 with 94 E4 works. Now the preceding bytes must be E6 AF,
since 比 encodes as E6 AF 94. They cannot end a valid Byte segment
or form packed data. They must be a native word for 豈 or 姣.
These three JS cells produce exactly 比亥 in C++ and start with
completed lead one and no unfinished prefix. Thus 豈 or 姣 must
be available in the queue before these three words.

## Closing the pending alphabet

For each successive essential block, overestimate all possible
queue characters. Begin with the previous alphabet. If a possible
character has a native word under this assignment, add every C++
character it produces, iterating to closure. Byte and packed copies
merely rotate the queue. This ignores order and multiplicity.

The checker verifies the required boundary conditions during
closure. On 20, starting at a complete C++ boundary, a native
word could leave a prefix only if its first byte were a valid
singleton and its second byte a possible Shift JIS lead. All such
cases are excluded by direct checks of both bytes. On 25, no
eligible packed character is available in the closures where this
test is used. Thus each successful native word consumes exactly
two UTF-16BE bytes. On 26 one cannot even begin a native word
unless the first byte is in C2–F4 and the second in 80–BF.

The assignment-15 closure from ± is exactly {±, Ą, ”}. Taking
the union over all second assignments gives 57 characters.
Neither set has a native UTF-8 starter, ruling out a finish within
three essential blocks. Among all third assignments only 25 can
supply a starter. Its closure on those 57 characters has size 86,
with starters 膜 and 臧.

For a prospective fourth block on 26 keep a set of character
candidates and a set of possible unfinished byte prefixes.
Initially use those 86 characters and the empty prefix. Combine
every prefix with each candidate native word, add all completed
UTF-8 characters and save the residual prefix. Reject invalid
UTF-8 and extra supplementary outputs. Packed and canonical Byte
words require an empty prefix and add no new characters.

If the completed lead is temporarily zero, a nonempty prefix must
remain by the chosen interval. The next JS character need not be
in the alphabet yet. But this prefix and the next native word have
at least three bytes, so must complete the UTF-8 spelling of that
JS character first. Enumerate all native words with all proper
nonempty prefixes of their own UTF-8 spellings and include every
such transition. This closes the remaining case. The resulting
278 characters and 15 prefixes contain neither terminal character.
Consequently at least five essential blocks are needed.

Finally allow any number of successive assignments after the
initial 15 block, excluding Hanzi before the terminal block.
Iterating the same Kanji-only closures to a joint fixed point gives
exactly ten characters, no packed candidate and no native UTF-8
starter. So a second Hanzi block is required before the terminal
block.
