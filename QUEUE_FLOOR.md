# Thirteen essential declarations for unequal reader boundaries

Take a successful [paired declared route](paired.py) on which a Unicode
scalar ends at a different raw byte offset in the two readers. Under the
[block floor assumptions](BLOCK_FLOOR.md), **at least 13 declaration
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
ten singletons U = S ∪ {考, 蕉, 邯, 驼}. Consequently a finish within
three blocks requires either a singleton in U or a block on 26
taking the queue to a singleton in S.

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
single-byte page contains one. For 25, 28, 29 and 30 the verifier
closes the four-character alphabet directly and finds neither packed
characters nor starters. On 20 the only possible change opens a shift
from ¤ with prefix E8. The next character must be one of the other
three, each impossible by the inactive count. Thus the queue still
has length at least three and no starter after nine blocks. It cannot
meet U or make a native change on 26 to reach S.

At the ninth block skip a single-byte assignment if the incoming
queue has no starter. Such a page cannot add a starter. A changed
queue grows to length at least two, excluding U as well. Under these
two reductions the numbers of circular queues through nine blocks
are 1, 10, 36, 130, 480, 1,914, 8,368, 38,567 and 168,563. None is in
U. Closing the last set on 26 gives 168,996 queues, none in S. This
rules out every finish in at most twelve blocks. No limit on queue
length or number of transitions within a block was imposed.

## Consequences for bit prices

There are at least 13 declarations and 14 essential data segments.
Two blocks before the terminal one contain Hanzi by the block
proof. The terminal block uses at least one Kanji and one Hanzi
header and three native cells. For each of the other ten blocks
charge the cheapest of one Kanji, two Numeric characters or two
Alphanumeric characters with the corresponding header. The packed
cases require at least two characters when no native is present on
25. This gives **491, 519 and 547 unpadded bits** for narrow,
middle and wide candidate counts respectively.

For the stronger hypothesis that every JS word has a declared
aligned spelling, let X denote the previous expanded optimum and Y
the paired price. In the [count inequality](COUNT_FLOOR.md), retain
13 declaration charges, three Hanzi margins and eleven Kanji margins.
Either packed margin is larger than the Kanji margin, and any Byte
margins are additional. For example wide X and middle Y satisfy

    1003 Y ≥ 299 X + 243048.

The [34-copy example](PULSE_EXIT.md) has X = 21,696 and Y = 10,174.
The uniform bound above gives 6,711 bits there. Charging that specific
plan's additional declarations and segments gives 8,880 bits as in
the count proof.
