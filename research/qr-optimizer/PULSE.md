# From 40-L to 26-L with the same 1,059 bytes

The opt-in [paired encoder](paired.py) reduced a synthetic QR from
177×177 to 121×121 modules, a **53.27%** saving before the quiet zone.
Both pinned readers recover all 530 characters and level L. The C++
reader recovers all 1,059 prescribed bytes. The comparison uses the
previous expanded optimizer on exactly the same input. Results depend
on how these two readers interpret native modes under ECI. Other
scanners and general interoperability remain untested.

| Copies | Level | Previous minimum | New minimum | Area saved |
|---:|---|---|---|---:|
| 37 | L | [40 at 22,857 bits](out/pulse/dot-37-L-previous.png) | [26 at 10,713 bits](out/pulse/dot-37-L-paired.png) | 53.27% |
| 38 | L | [40 at 23,397 bits](out/pulse/dot-38-L-previous.png) | [26 at 10,929 bits](out/pulse/dot-38-L-paired.png) | 53.27% |
| 26 | M | [39 at 16,917 bits](out/pulse/dot-26-M-previous.png) | [26 at 8,337 bits](out/pulse/dot-26-M-paired.png) | 51.08% |
| 15 | Q | [37 at 10,977 bits](out/pulse/dot-15-Q-previous.png) | [26 at 5,961 bits](out/pulse/dot-15-Q-paired.png) | 46.22% |
| 11 | H | [38 at 8,817 bits](out/pulse/dot-11-H-previous.png) | [28 at 5,253 bits](out/pulse/dot-11-H-paired.png) | 41.74% |

## Where the savings come from

The [input generator](pulse.py) fixes 33 initial scalars, n copies of
a 12-scalar body, then 53 final scalars. There are 171 + 24n bytes.
In each body JavaScript decodes Hanzi. The C++ reader applies the
declared interpretation to the concatenated bytes.

| Assignment | Raw hex | JavaScript | C++ |
|---|---|---|---|
| 30 | A1A4 A1CD A1A4 A3A4 A1A4 A1E7 A1A4 A1FB A1A4 A1C9 A1A4 | ·⊥·￥·＄·←·∩· | ·￥·＄·←·∩·℃· |
| 28 | A1E6 | ℃ | ⊥ |

When the body starts, C++ has already produced ·⊥. Its next twelve
characters match the body from position three, then supply ·⊥ for the
next body or tail. The dot stays fixed while the other six symbols
advance around a cycle. The previous optimizer needs twelve assignment
changes per copy. Two suffice here. At wide widths this costs
12 × 13 + 2 × (20 + 12) = 220 bits per copy. A separate
[all-lag theorem](LAG_PERIOD.md) shows this ratio is sharp among
Hanzi periods in its model.

In the head the bytes B7 AA on assignment 10 yield ·× in C++ while
JavaScript emits 藩. This takes the lead from one to two. The tail
first increases the lead again, then uses groups of three native
pairs on UTF-8 that yield just two C++ characters at a time. The
[exact plan](out/pulse/dot-37-L-paired.txt) starts with the full
target string and payload hex, followed by assignment, mode and
segment bytes. All intermediate positions are free in the proof.

## Lower bound on every accepted stream

Use the [joint reader contract](JOINT_FLOOR.md) and the
[forced declaration proof](TRANSFER_FLOOR.md). For this family the
shorter route has these exact lower bounds on the unpadded bit count.

| Versions | Previous expanded grammar | Joint reader lower bound |
|---|---:|---:|
| 1–9 | 2623 + 486n | 2601 + 212n |
| 10–26 | 2765 + 516n | 2721 + 216n |
| 27–40 | 2877 + 540n | 2833 + 220n |

The [independent checker](transfer_floor.py) starts from the known
text and bytes. The euro sign with byte 80 forces an initial
declaration. Relaxing C++ to choose an assignment at each scalar
shows no scalar can straddle a cut before a body and the next
assignment must change. At those forced cuts record each reader's
offset into the next body. Enumerate every C++ block ending and
every JS segmentation within a block. The longest matching C++ block
has 22 bytes. The resulting table gives costs in increasing width order.

| C++ and JS offsets | Head | Each non-final body | Final body and tail |
|---|---|---|---|
| (0,0) | 1238, 1318, 1376 | 486, 516, 540 | 1871, 1963, 2041 |
| (2,0) | 928, 972, 1008 | 212, 216, 220 | 1885, 1965, 2045 |

There are no transitions between these rows. For n ≥ 1 sum the
head, n−1 interior costs and the final window. The second row wins at
one and its increments are smaller. Only the first row is available
under the aligned rules. A zero-copy scan and an independent
[packing bound](cuts.py) give the intercepts. Complete passes without
any prescribed interior cuts match the formulas at 37 and 38 copies.

The encoder rebuilds and prices the repeated segments in every band.
For each listed example both PNGs attain the applicable prices and the
bound exceeds every earlier version's capacity in its own band.
At 37 copies, 39-L provides 22,496 bits and 25-L provides 10,208.
Each is too small for the respective optimum.

| Level | Previous maximum n | New maximum n | Maximum example | Next price vs capacity |
|---|---:|---:|---|---:|
| L | 38 | 94 | [1,214 scalars, 2,427 bytes](out/pulse/dot-94-L-paired.png) | 23,733 > 23,648 |
| M | 29 | 71 | [938 scalars, 1,875 bytes](out/pulse/dot-71-M-paired.png) | 18,673 > 18,672 |
| Q | 19 | 47 | [650 scalars, 1,299 bytes](out/pulse/dot-47-Q-paired.png) | 13,393 > 13,328 |
| H | 13 | 33 | [482 scalars, 963 bytes](out/pulse/dot-33-H-paired.png) | 10,313 > 10,208 |

All four new maxima passed both readers at version 40. The next
repeat exceeds capacity even at that version. These are maxima
for this family. Historical priority remains unverified.

## Replay

After [setup](README.md), run the following commands with assertions enabled.

```sh
export PYTHONPATH=.deps:.
python3 -B pulse.py
python3 -B lag_period.py
python3 -B compare_orbit.py --pulse
```

See the [measured prices and checks](out/replay-pulse.txt) and the
[text-only comparison](out/replay-compare-pulse.txt). The Java
comparison needs the JDK described in [PRIOR.md](PRIOR.md).
