# A sharp 49-scalar lower bound for the parallel-sign core

A **core** starts where the two readers leave simultaneous alignment and
ends at the next simultaneous alignment. At a JS word boundary alignment
means equal completed scalar counts and no unfinished C++ scalar.

Suppose one complete ECI 20 block in the core is the single word
`81 61`. JS reads ∥ (U+2225) and C++ reads ‖ (U+2016). Immediately
before the block, C++ has completed exactly one more scalar than JS.
**The core needs at least 49 Unicode scalars.** This allows arbitrarily
many completed scalars of lead elsewhere in the core.

There is a second result if the lead never exceeds one. Require some JS
word `(c,w)` with no positive assignment in `optimize.offers(c,True)[w]`,
treating an absent entry as empty. This is the precise meaning of
*uncopyable* here. Even allowing any such word in place of the specified
block, the separate minima are **49 scalars, 94 raw bytes and 1,685
standalone unpadded bits at version 27–40 widths**. One witness meets
all three and contains the specified block. For the specified isolated block,
[the 94-byte result](CORE_BYTES.md) also holds without a lead limit.
The [ordered proof](CORE_ORDER.md) gives uniqueness at either minimum
and a sharp penalty for a higher lead. For that same isolated block the
[bit proof](CORE_BITS.md) also removes the lead limit and gives
minima of 1,517, 1,617 and 1,685 bits in the three bands. The broader
uncopyable-word bit result retains the one-scalar limit. These bounds concern this type of core,
without any optimality claim for outer payloads or priority claim.

## Model and replay

Use the declared two-reader model of [JOINT_FLOOR.md](JOINT_FLOOR.md),
restricted to clean BMP text as in `mappings.clean`, without U+FFFD,
BOM handling or normalization. Each JS word gives one scalar. Admit
Numeric and Alphanumeric characters, native Kanji and subset-1 Hanzi
cells, canonical UTF-8 Byte on 26, and one- or two-byte Byte units on
the other supported labels. The latter have one byte on single-byte
pages. The JS reader rejects Byte on 0, 2, 25 and 30. The proof allows
native data on those declarations. Declarations take effect between words. C++ reads the whole raw
block between declarations. No implicit guessing, undeclared prefix,
surrogate pair, multi-scalar JS unit or four-byte Byte unit is included.

From the project root in the pinned replay environment run

```sh
PYTHONPATH=.deps:. python3 -B core_floor.py
```

The [checker](core_floor.py) calls [joint_floor.js](joint_floor.js) on
the installed JS reader and [source_eci.py](source_eci.py) for the C++
converter. This requires the existing project dependencies, Node 24.22.3
with @zxing/library 0.23.0, a C compiler and the pinned zxing-cpp 2.3.0
source archive, downloaded if absent. The run rebuilds the tables,
checks the [version 8-L witness](out/core/witness.png) with both readers and searches
both graphs. The [replay log](out/replay-core.txt), [input](out/core/input.txt)
and [segments](out/core/segments.txt) are included. Each segment line
records the assignment, mode and hexadecimal bytes. The proof rebuilds
these from the decoder tables.

## Reducing a core to a queue

Use the endpoint argument of [BLOCK_FLOOR.md](BLOCK_FLOOR.md). The
checker repeats the cell tests with all 14,079 clean native readings,
including 90 additional Kanji. It enumerates JS Byte units separately.
For shifted readings it retains all Shift JIS words, including 852
differing or C++-invalid aligned units. On 28 and 29 there are 11 and
2 differing clean readings. Other aligned Byte units simply copy.
A native cell cannot leave a partial C++ character on 28, 29 or 30.
Its second byte is at least 64, excluding a GB18030 digit there.

A negative completed lead could return to zero only if a two-byte JS
word supplying two C++ outputs ended with a byte alone spelling the
current JS scalar. The checks rule this out. A first positive lead needs
the first byte alone to spell that scalar. Two of the three starts leave
¦ or ®, which can only be copied. The remaining first word is ” as
`A1 B1` on 15, leaving ±. At the other end a shifted 20 pair cannot
end in its JS singleton. A packed ASCII closing word on 25 would require
a zero byte. The only possible last longer C++ spelling is then UTF-8
亥 ending in its native `BA A5`. Working backwards forces 比 as
`94 E4`, then 豈 or 姣 as `E6 AF`. These last three JS words produce
比亥, so they start with the single pending scalar 豈 or 姣.

Keep the queue of completed C++ scalars ahead of JS and an unfinished
C++ prefix with its assignment, if any. Each step removes the first
queued scalar and appends the C++ outputs from its JS word. When only
a prefix remains, require the first output to match the JS scalar just
read and append the rest. Check all proper prefixes of that scalar on
25 and 26. A pending 20 prefix always has a nonempty queue as follows.

Call a scalar inactive if it has no native, packed, or exceptional Byte
word in the enumeration. The number of inactive queued scalars minus
the indicator of a pending 20 prefix cannot decrease. Opening such a
prefix adds an inactive halfwidth character. Retaining one uses a
two-byte Shift JIS or native word, hence an active scalar. Closing one
can consume at most one inactive scalar. Outside a shift, an inactive
scalar can only be copied. Both endpoints have difference zero, so
keep only equality throughout, as in [QUEUE_FLOOR.md](QUEUE_FLOOR.md).
In particular a closing 20 word must be an inactive singleton and
produces just one complete pair. This also excludes an empty queue
with an unfinished 20 prefix.

## Unrestricted lead at other positions

Allow any cyclic rotation for free whenever there is no unfinished
prefix. This covers aligned copies and relaxes their cost. The forward
search from ± needs at least seven steps to reach the singleton ∥.
The marked block then leaves the singleton ‖.

Search backwards from the two possible singleton queues before the
three terminal words, charging those three steps initially. For each
possible suffix of zero, one or two emitted scalars, invert the aligned
word table. To recover an earlier partial reading on 25 or 26, encode
the suffix, append the current unfinished prefix and strip one or two
JS bytes. The nonempty remainder must be a proper prefix of the first
output. A pending 25 or 26 prefix necessarily produces an output on the
next admissible word. On 20 enumerate every C++ pair for the output
and join its trail to the new prefix to recover the JS word. Invert
the empty-queue matches separately.

Through 22 steps this reaches 677,638 states. Form all 2,108,245
submultisets of their queues. Now search forward from ‖ through 17
steps. With h steps left to this cut, at most h current queue entries
can disappear. If the queue length is n, some submultiset of size
max(0, n − h) must therefore occur in the reverse table. This safe
test discards many states even though it ignores order and the prefix.
Earlier visits dominate later ones. Check every remaining transition
for a meeting, including the final layer. No meeting exists. A suffix
of length at most 39 would split into at most 17 forward and 22
reverse steps. Thus the minimum total is at least 1 + 7 + 1 + 40 = 49.

## One completed scalar at most

Use the same word transitions without free rotations. In a singleton
queue an aligned copy leaves the state unchanged and every such word
has a positive aligned offer. Removing it cannot increase bit cost.
Keep the preceding assignment and mode, the unfinished prefix, the
queue and whether an uncopyable word has occurred. Dijkstra's algorithm
runs separately with one unit per word, raw byte lengths and wide bit
prices. Each native cell costs 13 bits, each Byte octet 8, with headers
on mode or assignment changes and 12 bits per assignment change,
including the first. The lower bound grants hypothetical packed runs
free data and headers. The returned witness uses no packed characters,
so the relaxation leaves the minimum exact. The replay verifies its
prices at all three widths.
