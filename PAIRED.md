# Smaller symbols by tracking the readers separately

On two synthetic inputs, [paired.py](paired.py) reduces the previous
expanded optimizer's minimum grid from **133×133 to 117×117**, a
22.61% area saving before the quiet zone. In each comparison the
Unicode string, raw payload and correction level stay fixed.
An independent [two-reader lower bound](JOINT_FLOOR.md) certifies
each new price and excludes every smaller version.

| Repetitions | Level | Characters | Bytes | Previous optimizer | New minimum |
|---:|---|---:|---:|---|---|
| 17 | L | 136 | 268 | 17, 5,026 bits | 16, 4,574 bits |
| 34 | M | 238 | 472 | [29, 9,636 bits](out/orbit/34-M-previous.png) | [25, 7,940 bits](out/orbit/34-M-paired.png) |
| 45 | L | 304 | 604 | [29, 12,474 bits](out/orbit/45-L-previous.png) | [25, 10,118 bits](out/orbit/45-L-paired.png) |
| 49 | L | 328 | 652 | [30, 13,506 bits](out/orbit/49-L-previous.png) | [26, 10,910 bits](out/orbit/49-L-paired.png) |

### What changed

In the pinned zxing-cpp 2.3.0 reader, a declaration of an
interpretation for the bytes, called ECI, governs a whole block.
The JavaScript reader @zxing/library 0.23.0 interprets individual
Kanji and Hanzi segments according to their modes. A single block
can give one reader more characters at an intermediate byte offset.
This lets the encoder change modes while keeping an assignment and
saving declaration bits. Both readers must return the full requested
text and correction level. The C++ reader must return all prescribed
bytes. Verification uses clean PNGs and the exact paths in [emit.py](emit.py).

This is an **opt-in experiment with these two readers**. It uses
assignments across native modes outside the earlier reversible
table rules. Other readers, camera scans and strict standards
interoperability have not been verified. The earlier [area
theorem](VERSIONS.md) concerns its original pair of grammars.
The new results compare with its expanded optimizer, using the
same external reader checks. Historical priority is unverified.

### How the six-character repetition works

The [generator](orbit.py) fixes a head, n repetitions and a tail.
The repeated text is 癸癸帷帷帷癸. Its raw bytes are
B9 EF E1 A1 E1 A1 9B E7 E1 A1 E1 A1.
In the new plan the C++ reader has already produced the first
癸 when JavaScript arrives at this block. Here is one repetition
at middle and wide count widths.

| ECI | Mode | Bytes | JS | C++ |
|---:|---|---|---|---|
| 29 | Hanzi | B9 EF | 癸 | 癸 |
| 29 | Kanji | E1 A1 | 癸 | 帷 |
| 29 | Hanzi | E1 A1 | 帷 | 帷 |
| 20 | Kanji | 9B E7 | 帷 | 帷 |
| 20 | Hanzi | E1 A1 | 帷 | 癸 |
| 20 | Kanji | E1 A1 | 癸 | 癸 |

The last C++ character supplies the start of the next repetition
or tail. This restores the original one-character difference.
Near the end the raw bytes E6 AF 94 E4 BA A5 under UTF-8 give
比亥 in C++. The JavaScript reader consumes two Kanji pairs and
one Hanzi pair giving 豈比亥 and finishes at the same text position.

The previous optimizer requires matching scalar boundaries.
It must use the aligned row of the [lower bound](JOINT_FLOOR.md).
At middle widths that row pays for six declarations, versus two
in the shifted row. Each declaration costs 12 bits. Thus each
repetition saves 48 bits after paying for the longer head and tail.
At narrow widths two Hanzi cells on 29 in the shifted route use
Byte instead, saving one bit apiece. The aligned optimum there
uses Byte on 29 for three cells. At n=0 the old plan is optimal.

### Proof of attainment

For n ≥ 1, insert n−1 copies of the appropriate nonfinal body
between the head and the final body plus tail. On both routes
every inserted body opens on 29 after 20 and ends on 20 before
29. No segments merge across those cuts. The previous optimizer's
aligned body uses assignments 29,20,29,20,29,20. The shifted one
uses the assignments in the table. In both constructions the
incoming text position in each reader is reproduced six scalars
later and 12 bytes later. Thus the induction works at every n.
The [replay](out/replay-orbit.txt) checks construction prices at
all three widths through n=107, the first count too large even
at 40-L. It verifies the earlier prices on the displayed examples
via [disjoint packing bounds](cuts.py).

At each correction level a new set of inputs fits a single
physical symbol. For the largest fitting input the links show
the actual version 40 result.

| Level | Previous maximum n | New maximum n | New bits | Capacity |
|---|---:|---:|---:|---:|
| L | 88 | [106](out/orbit/106-L-paired.png) | 23,518 | 23,648 |
| M | 69 | [82](out/orbit/82-M-paired.png) | 18,478 | 18,672 |
| Q | 48 | [57](out/orbit/57-Q-paired.png) | 13,228 | 13,328 |
| H | 36 | [42](out/orbit/42-H-paired.png) | 10,078 | 10,208 |

### Search and reproduction

The search advances by one JavaScript scalar. Its state records
both reader offsets in the bytes, the C++ scalar position, active
assignment, mode and packing phase. To cover the next JS word,
consume complete C++ scalar words until the C++ byte cursor has
reached or passed the new JS cursor. A declaration change is legal
only where the cursors meet. Native modes can decode independently
of that assignment. The least cost per state suffices because the
remaining choices depend only on that state and the fixed input.
This implements a particular table model. The separate lower bound
uses whole C++ blocks and JavaScript segments to establish optimality
on this family. General inputs may have cheaper encodings outside
the search.

After [setup](README.md), run the following in the repository.

```sh
python3 joint_floor.py
python3 orbit.py
python3 -m unittest -v test_paired test_emit
```

The command below emits the 45-repeat example. Supply your own
text and hex bytes in the first two arguments for a different input.

```sh
python3 paired.py "$(sed -n '1p' out/orbit/45-L.txt)" "$(sed -n '2p' out/orbit/45-L.txt)" example.png --level L
```

The [saved plan](out/orbit/45-L.txt) gives the exact Unicode
string, then the hex payload, then assignment, mode and hex bytes
for each segment. The CLI also considers the previous optimizer's
plan and returns a PNG only after verification in both readers.
