# Four ASCII rotations preserve the direct-exit bounds

Use [the direct-exit setting](NOJOIN38.md). Start at a marked dot
in S, with arbitrary positive unmatched queue q. Continue in S and
on one final declared single-byte assignment C. Count joins only on
the non-ASCII base masks from the dot through closure. Allow ASCII
steps at any point after the dot. Unless specified, d ≤ 3.

| ASCII allowance | Zero joins | At most one | At most two | Unrestricted |
|---|---:|---:|---:|---:|
| 0 through 4 | 38 | 37 | 16 | 15 |
| 5 or more | 11 | 10 | 10 | 10 |

Each entry is the **minimum number of non-ASCII C words**.
In particular, a fifth ASCII step permits a zero-join exit with
16 data bytes including ASCII. With d ≤ 4, the minimum falls to ten
C words even with zero ASCII, joins or eligible Kanji. These results
concern suffixes of a fixed-text and fixed-payload comparison. Each
upper bound has a complete input, which may differ across entries.

## Reverse traversal

Use the same terminal and two-mark arguments as in
[NOJOIN38.md](NOJOIN38.md). Every C word and S cell emits high
bytes, as does every descendant of a mark. An ASCII step must move
a low byte from the front of q to the back. Both marked letters and
their mutual adjacency are unaffected. A wrapped pair has its second
letter at the front, so no such step can change its orientation.
This preserves the forward distance test.

Undo ASCII by moving a trailing low byte to the front. Try zero or
more such moves **before every inverse step** in both C and S. No
complete rotation is needed since that would reproduce the queue.
Record the ASCII count in addition to the original search key.
Reversing the shared suffix terminates because each inverse rotation
moves the rightmost A4 closer to the end. Each non-dot inverse S
step advances it two more places toward that end.

Run the search with four rotations at each of the four join caps.
The old inputs with zero rotations still attain the minima. At zero
joins, permitting every rotation leaves a lower bound of eleven.
At other join counts the [unrestricted bound](ROUND_PRICE.md)
already supplies ten, and also gives ten at d ≤ 4.

There is a further necessary condition at d ≤ 3 with any ASCII.
Forbid eligible base Kanji pairs **in C alone**. Discard those
inverse C rules and keep the original relaxed distance test.
The minimum C count is at least **87** through four joins, **23**
through five and **22** without a join cap. The first bound uses
exclusion through 86, where the three-unit C reservation still holds.
These are lower bounds, with no full-input sharpness claim.

## Examples and controls

The five-rotation witnesses leave B7 7D A7 before the dot. The dot
consumes B7 and appends A1 A4. The first ASCII step now sends 7D
to the back. Four more rotations preserve this byte until a base
Kanji pair 81 7D consumes it. Both witnesses spend three d.
The four-unit example has prefix residual B7 ED A7 instead.

| Case | C words | Strict minimum, bits / M version | Constructed expanded | Expanded minimum |
|---|---:|---:|---:|---:|
| Five rotations, no joins | 11 | 757 / 6 | 497 / 4 | 497 / 4 |
| Five rotations, one join | 10 | 701 / 6 | 489 / 4 | 489 / 4 |
| Four d, zero rotations or joins | 10 | 560 / 5 | 321 / 3 | 292 / 3 |

The program checks the stated suffix prices on explicit factorizations.
It verifies these and the separately minimized encodings with both
readers on the same input and level M for each row. For replay, run
the [zero-ASCII checks](NOJOIN38.md), then `python3 rotated38.py`.
The log is `out/replay-rotated38.txt`. The three constructed pairs
are saved as `out/rotated-*.png`. Historical priority remains open.

The four-d input has 17 Unicode scalars and 22 bytes.

    ”±‘Ąˇ恣·эА€эР€§ЈВ»
    a1b1a1c0a1aea1b7eda7a1a4fdc088fdd088a7a3c2bb

[Disjoint cuts](cuts.py) reproduce both optimized prices for all
three rows. The [reader projection](PROJECTION.md) independently
gives the three expanded prices. The six optimized images have
names ending in `-minimum.png`. In particular the four-unit
example retains 841 of 1,369 modules, a saving of 38.57% before
the quiet zone. The 10-word restriction applies to the displayed
construction, while the 292-bit minimum permits every segment order.
