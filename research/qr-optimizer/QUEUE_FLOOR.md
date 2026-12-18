# Fourteen essential declarations for unequal reader boundaries

Take a successful [paired declared route](paired.py) on which a Unicode
scalar ends at a different raw byte offset in the two readers. Under the
[block floor assumptions](BLOCK_FLOOR.md), **at least 14 declaration
blocks contain native data or packed data on assignment 25**. The result
includes all 7,117 Hanzi spellings. Rotation of the pending Unicode
string between blocks is allowed free of charge in this proof.

Run `PYTHONPATH=.deps:. python3 -B queue_floor.py` after the block
and [cost](COUNT_FLOOR.md) checks. See the [script](queue_floor.py)
and [replay](out/replay-queue-floor.txt). Neither sharpness nor
historical priority is established.

## A conserved count for Shift JIS

Use one excursion between simultaneous raw and text alignments, with
no such alignment in its interior. At a JS word boundary let q be the
queue of completed C++ scalars ahead of JS and p the unfinished C++
prefix. The [nonnegative lead proof](BLOCK_FLOOR.md) makes q a genuine
string. A nonempty q supplies its first character to the next JS word.
Append the C++ scalars ending in that word. If q is empty, p must be
nonempty at an interior boundary and the first new C++ scalar must
equal the JS character just read.

Call a scalar inactive when JS has neither a native spelling nor a
packed spelling. The quantity

    number of inactive characters in q − [p is nonempty on assignment 20]

cannot decrease. A consumed inactive scalar requires Byte. Its bytes
reproduce it, except possibly on 20 with a pending lead. Two-byte
Shift JIS Byte words are themselves Kanji options, so an inactive
character there has just one byte. If that byte ends a pending pair,
the subtraction disappears. Opening a pending lead on 20 requires a
native word with a singleton high first byte and a lead second byte.
The first byte gives an inactive halfwidth character, covering the
subtraction. On every other assignment, Byte words necessarily start
and end aligned. In particular a UTF-8 lead cannot continue a prefix,
25 has no Byte words, and on 28, 29 and 30 each successful word ends
aligned. The checker audits the Byte mappings and high leads directly.

The quantity starts and ends at zero. Therefore **all queued characters
are active**, except for exactly one inactive character during a
Shift JIS shift. On 20 completed queue length stays constant. At an
aligned start a two-singleton native decoding would produce an inactive
first character and leave no prefix, violating conservation. With a
pending prefix, a two-byte word must retain a prefix, as only consuming
the inactive singleton can pay for realignment. Either way exactly one
C++ scalar completes per JS scalar.

The first divergent JS word is now forced to be ” on 15, leaving ±.
The other two seeds leave inactive characters. Any nonidentity use of
± on 15 introduces inactive Ą, so the queue after the first block is
exactly ±.

## Work backwards through the last blocks

The forced terminal triple on 26 is 豈比亥 or 姣比亥. Immediately
before it, q consists of its first character alone and p is empty.
Canonical Byte and packed copies preserve a singleton. If any native
word precedes the triple in this block, consider the last such word.
Its final C++ scalar must be the singleton, since it ends at a
complete boundary. No native word spells either B1 88 or A7 A3,
the respective UTF-8 suffixes of 豈 and 姣. Thus the terminal
block starts with a singleton in T = {豈, 姣}. The same argument
excludes an earlier block on 26 changing another queue to T.

For a singleton target, consider its possible predecessors through
one block on an assignment other than 26.

* A single-byte assignment cannot reach a singleton by a native
  change. Every native word produces two characters and increases
  queue length. Packed and Byte words only copy.
* On 28, 29 and 30 the length is constant. Follow native substitutions
  backwards to closure on the fixed assignment. On 20 the same holds,
  with one additional possibility. Starting with a singleton, an
  opening shift leaves just its inactive first output and a pending
  lead. Its forced single Byte returns that output's original byte.
  This pair of steps therefore decodes the reversed native word.
* On 25 an aligned native predecessor is found by reversing the
  UTF-16BE value. Consider the last packed word if any. It realigns
  the stream, since native words have even length. Just before that
  packed character the queue contains that single ASCII character.
  No UTF-16BE output can supply ASCII because the data contain no
  zero byte. The immediately preceding JS word must therefore have
  completed no character, which forces another packed word starting
  aligned. The two literal ASCII bytes would spell the resulting
  singleton in UTF-16BE. The checker rules this out throughout each
  required reverse closure.

Apply this calculation to T, retaining identity moves throughout.
The queues that could finish within two essential blocks lie among
six singletons S = {豈, 姣, 粂, 崖, 漯, 蓿}. Applying it to S gives
ten singletons U = S ∪ {考, 蕉, 邯, 驼}. To cover an intervening 26 block, consider the last native word before
a singleton in S, again ignoring final copies. There are only two
matching UTF-8 suffixes.

| Singleton | UTF-8 | JS native suffix | JS character | Required preceding native |
|---|---|---|---|---|
| 漯 | E6 BC AF | BC AF | 集 | 86 E6, absent |
| 蓿 | E8 93 BF | 93 BF | 徳 | B3 E8 for 宠 |

The required preceding word ends in E6 or E8, so it is native. Its
first byte must end the UTF-8 spelling of the JS character in column
four. Indeed the queue just before the final native holds exactly that
character. The prefix contains just E6 or E8 and the native completes
one C++ character. The preceding native must have supplied the queued
character on its first byte.

In the surviving row the previous bytes are E5 BE from 徳, again
necessarily native, spelling 蠕 or 寰 in JS. Thus three native words
produce 徳蓿 and require exactly 蠕宠 or 寰宠 in the queue at their
start. Neither member of either pair has a UTF-8 suffix spelling a
native word, ruling out an earlier native contribution in the same
block. Byte rotations preserve the circular queue. Altogether a
finish in at most three blocks requires one of the ten singletons in
U or one of these two circular pairs.

## Forward check

An inessential block rotates q. Store one representative per cyclic
rotation **between** blocks. Within a block, allow the first changed
word to consume any position in the incoming circular queue. Earlier
copies would just rotate the incoming queue. From then on use the
actual front, assignment and prefix. Record every reachable complete
boundary for the next block. Retain unchanged queues as well. Repeated
states can be discarded since all future possibilities depend only on
q, p and the assignment.

The verifier uses the pinned C++ decoder, strict incremental UTF-8
and UTF-16BE pairs. Supplementary characters are accounted for by
identical UTF-8 Byte spellings on both sides, as in the block proof.
A prefix with empty q is possible only on 25 or 26. Enumerate every
native and packed word with proper prefixes of its own C++ spelling.
Keep the continuations with the required first output, removing
that matched output before updating q. On 25 this includes either
parity of packed data. On 26 packed ASCII cannot continue a prefix.

One family grows without bound at the eighth block. When ·× enters
15, a nonidentity change gives ”¤ and may repeatedly replace ” by ”±.
The circular queue contains exactly one each of ”, ¤ and ×, plus
any number of ±. There is no packed character and no native UTF-8
starter. A starter requires first byte C2–F4 and second byte 80–BF.

One further block cannot produce a starter from this family. No
single-byte page contains one. On all pages except 20 and 26 the verifier
closes the four-character alphabet directly and finds neither packed
characters nor starters. On 20 the only possible change opens a shift
from ¤ with prefix E8. The next character must be one of the other
three, each impossible by the inactive count. Thus after nine blocks this queue
has length at least three and contains neither starters nor packed
characters. No tenth block can reduce its length. It cannot finish
within another three blocks.

For the finite search, observe that only 25 and 26 can decrease queue
length. On 25 each pair of packed characters decreases length by one,
but no new ASCII can be created on 25. Thus an incoming length r can
decrease by at most floor(r/2). On 26, without a native starter in the
incoming queue all moves are copies.

At the ninth block on a single-byte assignment, stop extending a
queue of length at least four without a starter. A further native
change increases length beyond four and no starter can be added.
The tenth block could not reduce it to a target of length at most
two. At the tenth block itself, only 26 needs testing for lengths
over four. Single-byte pages can be omitted entirely there. A change
on one would produce at least two characters and none of those pages
contains 蠕, 寰 or 宠. Unchanged queues are always retained.

Under these reductions the numbers of circular queues through ten
blocks are 1, 10, 36, 130, 480, 1,914, 8,368, 38,567, 172,683 and
314,788. None is among the twelve targets. This rules out every
finish in at most thirteen blocks without assuming any lead limit
or transition limit.

## Consequences for bit prices

There are at least 14 declarations and 15 essential data segments.
Two blocks before the terminal one contain Hanzi by the block
proof. The terminal block uses at least one Kanji and one Hanzi
header and three native cells. For each of the other eleven blocks
charge the cheapest of one Kanji, two Numeric characters or two
Alphanumeric characters with the corresponding header. The packed
cases require at least two characters when no native is present on
25. This gives **524, 554 and 584 unpadded bits** for narrow,
middle and wide candidate counts respectively.

For the stronger hypothesis that every JS word has a declared
aligned spelling, let X denote the previous expanded optimum and Y
the paired price. In the [count inequality](COUNT_FLOOR.md), retain
14 declaration charges, three Hanzi margins and twelve Kanji margins.
Either packed margin is larger than the Kanji margin, and any Byte
margins are additional. For example wide X and middle Y satisfy

    1003 Y ≥ 299 X + 260754.

The [34-copy example](PULSE_EXIT.md) has X = 21,696 and Y = 10,174.
The uniform bound above gives 6,728 bits there. Charging that specific
plan's additional declarations and segments gives 8,880 bits as in
the count proof.
