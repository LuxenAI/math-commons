# What does it cost to get four characters ahead?

For the [two pinned readers](JOINT_FLOOR.md), start with the euro
sign and byte 80, then establish a specified C++ lead. At each
following word JavaScript reads one scalar and C++ reads either one
or two. Require the C++ text so far to be exactly the JavaScript
text followed by the specified pending characters at the end of the
setup. In this model the sharp **additional** costs are

| Pending text | Fewest words, copyable | Fewest words, broader | Bits 1–9 | Bits 10–26 | Bits 27–40 |
|---|---:|---:|---:|---:|---:|
| ·⊥ | 32 | 30 | 871 | 912 | 944 |
| ·⊥·⊥ | 92 | 88 | 2,294 | 2,422 | 2,502 |

The bit minima are the same in both catalogues. Add 32, 40 or 40
bits for the euro and its opening declaration. The cheapest four-lead
plan at every width takes **92** additional words. The [physical
example](LEAD_FOUR.md) pays exactly these costs. The word minima in
the broader catalogue come from different text and bytes. Each
minimum describes a search over setups. A fixed-input comparison
holds its input unchanged.

## Model

Use clean non-ASCII BMP characters excluding U+FFFD and U+FEFF.
A word is a native Kanji or Hanzi cell, a one- or two-byte Byte
unit, or one three-byte UTF-8 scalar in Byte on 26. Require one
valid declared assignment per word, successful individual conversions,
and the same output in the actual concatenation. The copyable
catalogue also requires an aligned declared spelling for the same
JavaScript scalar on the same bytes in the expanded optimizer. In
the broader catalogue this restriction is removed.

This covers setup with nondecreasing lead. It excludes conversions
spanning multiple words and periods of decreasing lead. The
[whole-symbol lower bound](LEAD_FOUR.md) uses a separate search
without this setup restriction. Prices here are unpadded, with
fixed count widths and no charge for the following body. As in the
[rate proof](MIXED_RATIO.md), relax count overflow for the lower
bound. The witnesses all fit the count fields. At narrow widths a
setup alone can exceed a version's total data capacity.

## Proof by interval refinement

The [checker](lead_setup.py) queries the JavaScript segment decoder
and C++ converter. An ASCII first byte cannot start a multibyte
JavaScript character. Only assignments 20, 26, 28 and 29 can return
one character from two Byte bytes here. The native checks take the
full ranges accepted by the [decoder](joint_floor.js). The remaining
three-byte UTF-8 words are identity steps. We get 339,678 copyable
labels and 340,520 broader labels. These include edges that cannot
be used on a successful path.

As long as the outputs agree exactly, any first divergence must be
of the form c → cd. A discrepancy between two characters already
emitted cannot be repaired by appending more text. Deleting any
earlier identity words cannot increase the price, since direct
mode and assignment changes cost at most the changes via intermediate
labels. The only three starts in either catalogue are

| JavaScript | Pending d | ECI | Mode | Hex |
|---|---|---:|---|---|
| ˇ | ¦ | 21 | Hanzi | A1A6 |
| ‘ | ® | 9 | Hanzi | A1AE |
| ” | ± | 15 | Hanzi | A1B1 |

Keep a queue of pending C++ characters. The next JavaScript character
must be its front c. On a rule c → d or c → de, remove c and append
the right side. Every pending character has at least one descendant
in the terminal queue. Viewed around a circle, each character's
descendants form one contiguous interval. Replacing the front by
one or two children at the back preserves their cyclic order, which
proves this invariant by induction.

Label the initial pending character with a rotation of the target
string. On a one-child step pass its label unchanged. On a two-child
step partition its label at any interior cut and pass the consecutive
parts in order. Trying all rotations accounts for the unknown position
of the final front. Every successful computation has such a labelling.

For a substring s, compute possible ancestor characters. For a
singleton begin with its character. For every split s = uv include
the parent of any two-child rule whose children are possible
ancestors of u and v. Close backwards under all one-child rules.
This terminates by induction on length and finite reachability.
Discard a label only if its character fails this necessary test.
This ignores the timing of the expansions, which is enforced by
the actual queue search.

Use Dijkstra's algorithm on queues of labelled characters with the
last assignment and mode. Every label is nonempty and the label
lengths sum to the target length, so the graph is finite. Charge
13 bits per native word or eight per Byte byte, plus 12 per
assignment change and the appropriate incoming header whenever
mode or assignment changes. Start from each possible euro assignment.
For word count alone use unit weights and drop the two header fields.
Accept the exact ordered target, regardless of its annotations.
The projection of any successful setup is a walk of no greater
cost. Overlapping mode choices and extra declarations can only
increase the real price above this relaxation.

For equality, the checker reconstructs the terminal walks, groups
segments and declarations separately, then checks the full emitted
text in both decoders and prices the actual data stream. This is
important since individual word checks alone would give only a
lower bound. Run `PYTHONPATH=.deps:. python3 -B lead_setup.py`
for all sixteen searches. The [replay](out/replay-lead-setup.txt)
includes counts and witnesses. Historical priority is unverified.
