# A C++ boundary shift in 67 native characters

Take an accepted automatic stream made of Kanji and subset-1 Hanzi.
Use the [two-reader assumptions](PROJECTION.md) and the clean native
alphabet of [CORE_NATIVE_ALIGN](CORE_NATIVE_ALIGN.md). A declared
competitor must give the same text in both readers and the same raw
bytes in C++. It may use any permitted modes and assignments.

The JS words in the competitor are forced to agree with the automatic
two-byte words. **C++ can shift its scalar boundaries.** The
[input](out/core-native-shift/input.txt) below has 67 characters and
134 bytes. Its shifted reading reaches a completed lead of two.
This also disproves universal C++ alignment if printable ASCII is
allowed in addition to native cells.

Measure the completed lead after each JS scalar by the number of
complete C++ scalars read so far minus the number of JS scalars read.
An unfinished C++ scalar does not count. A shift starts at a common
boundary with equal completed counts and ends at the first subsequent
boundary with both properties. An aligned single word is excluded.

* At completed lead at most **three**, the shortest shift uses **67**
  characters. No shift of length at most 67 at this lead contains an
  exceptional cell from the list below.
* At completed lead at most **two**, no shift of **any** length contains
  an exceptional cell. Thus inserting one into a native-only stream
  rules out every declared reading within that cap, even with several
  disjoint shifts.

These are results for native-only automatic streams. The lower bounds
leave larger leads and streams with ASCII open.

## Verified images

| Reading | Version | Bits at its version |
|---|---|---:|
| [Automatic](out/core-native-shift/automatic.png) | 7-L | 1,223 |
| [Cheapest declared](out/core-native-shift/declared.png) | 8-L | 1,518 |
| [Shifted declared](out/core-native-shift/shifted.png) | 11-L | 2,295 |

All three images round-trip in the pinned readers. Each has a segment
list in the same directory. The shift witnesses a possible competitor.
Using it as the optimal declared price would overstate the savings.
For this input the JS automatic projection attains 1,223, 1,273 and
1,323 bits in the three bands. The [full declared check](parallel_full.py)
enumerates C++ assignments and whole JS segments ignoring the lead cap.
Its minima are 1,518, 1,573 and 1,623 bits, attained by separate
[declared plans](paired.py). The saved declared image uses the
narrow-band optimum.

The [word file](core_native_shift.txt) lists character, declared ECI,
native mode and hexadecimal bytes. Suppress all assignments for the
automatic stream, and coalesce equal adjacent labels in either stream.
The declared reading begins with ” on 15, giving ”± in C++. On the
25th character 支 on 9 supplies Φ§ and the lead becomes two.
The three cells 謠℃握 on 26 supply 握戬, reducing the lead to one.
At the end, 豈比亥 on 26 supply 比亥, closing the shift.

## Finite transition table

The [Python checker](core_native_shift.py) first replays the JS
alignment proof. There are 13,989 automatic pairs over 10,416 non-ASCII
BMP scalars. In a declared stream the initial declaration must precede
the first data. A change of assignment can occur only at a JS boundary
and cannot cut an unfinished C++ character. Allow an arbitrary effective
assignment at every eligible word. This includes the aliases via
[the reader model](JOINT_FLOOR.md). JS can always preserve its original
native mode under that assignment.

For an automatic pair (c,w), at a complete C++ boundary, enumerate
every assignment on w. Keep only outputs in the native alphabet, and
allow a proper prefix of a further character.

* Single-byte pages finish at the word boundary. UTF-16BE consumes
  exactly one two-byte BMP word since the text cannot contain
  supplementary characters or unpaired surrogates.
* On 20, 28, 29 and 30, no initial byte of a native word can alone
  give any target character. With these double-byte decoders a
  successful word therefore ends at a complete boundary.
* On 26 keep any unfinished UTF-8 prefix that can still yield a target.
  There are 369 nonempty possibilities. From such a prefix exactly one
  character must complete on the next pair. If one byte was needed,
  the second byte must start the next prefix, since no target is ASCII.
  If two were needed, the pair finishes the character exactly. The
  checker builds these edges by splitting every target UTF-8 spelling
  and matching the remaining bytes to native words.

An ordinary edge (p,c,r,t) reads c with initial prefix p, leaving
prefix r and completing the C++ string t. There are 163,827 distinct
edges. No edge emits more than two characters. Whenever two complete,
the last one differs from c. Hence a negative completed lead could
never return to zero. Its final recovery step would have to complete
two characters with the second equal to the current JS character.

From a common boundary the first departure must thus emit two
characters starting with c. A whole pair cannot emit a single target
and also start a prefix. The sole departure is ” as A1 B1 on 15 with
extra ±. At any later boundary let q be the queue of completed C++
characters still to be read by JS. With q nonempty require its first
character to be c, remove that character and append t. With q empty
and p nonempty require t to equal c, leaving the queue empty. There
are 15 such continuations, and only 亥 can finish the shift. The state
with both q and p empty is terminal.

The twelve cells with no aligned declared spelling are

    — ⅰ ⅱ ⅲ ⅳ ⅴ ⅵ ⅶ ⅷ ⅸ ⅹ €

Each has only one shared native spelling. The table checks their
identity directly against the C++ assignments and the optimizer's
positive offers. A history bit records whether any of them was read.

## Exhaustion and shortest distance

The [C++ checker](core_native_shift.cpp) stores each queue of up to
three nonzero BMP characters, a nine-bit prefix identifier and the
history bit as a single integer. Hash collisions compare full keys.
The forward start after one word is the queue ± with empty prefix.
For lead at most two, breadth-first search exhausts 2,123,666 states
including the bit. Depth 256 is the last layer adding a state. The
unmarked terminal first appears at depth 66, the marked one never.

At lead at most three, search forward 30 more words from ± and
backward 36 from the empty terminal. Reverse edges strip a possible
output of length zero, one or two from the queue tail and prepend the
consumed character. Empty-queue edges require the entire remainder
to be empty. Both directions accumulate their own history bit.

Every successful shift of length at most 67 has a split inside these
two searches, since 1 + 30 + 36 = 67. Join equal queues and prefixes,
taking the logical OR of their history bits. The two reached sets
contain 2,997,554 and 2,875,517 states. Their minimum summed distance
including the first word is 67, and no marked join exists. The
verified witness supplies the matching upper bound.

## Replay

With [pinned dependencies](CORE_ORDER.md#replay) and a C++17 compiler,
run from the lab root.

    PYTHONPATH=.deps:. python3 -B core_native_shift.py

The [replay log](out/replay-core-native-shift.txt) includes table sizes,
BFS counts, prices and image checks.
