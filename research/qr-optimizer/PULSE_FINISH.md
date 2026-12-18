# Exact bit floors at four pulse grid records

The [entry theorem](PULSE_HEAD.md) extends to **every exit of up to
68 scalars with at most three completed characters ahead** under
the assumptions below. In this family all four best grid savings
stay sharp. The new inputs attain the least possible paired bit
prices at those grids. Each row fixes the text, raw bytes and
correction level for both encodings.

| Level | Scalars | Bytes | Expanded → paired | Unpadded bits | Paired spare | Grid saving |
|---|---:|---:|---|---|---:|---:|
| L | 498 | 997 | [39](out/pulse-finish/L-previous.png) → [25](out/pulse-finish/L-paired.png) | 21,624 → 9,996 | 212 | 54.26% |
| M | 413 | 827 | [40](out/pulse-finish/M-previous.png) → [26](out/pulse-finish/M-paired.png) | 17,729 → 8,439 | 57 | 53.27% |
| Q | 259 | 519 | [37](out/pulse-finish/Q-previous.png) → [25](out/pulse-finish/Q-paired.png) | 10,844 → 5,680 | 64 | 49.72% |
| H | 208 | 416 | [37](out/pulse-finish/H-previous.png) → [26](out/pulse-finish/H-paired.png) | 8,438 → 4,722 | 46 | 46.22% |

These synthetic inputs differ from the [previous records](TUNED.md).
At the same version pairs the new examples spend 188, 17, 53 and
22 fewer paired bits respectively. The M example exceeds 39-M
capacity by **one bit** in the expanded grammar. Savings
exclude quiet zones. Only the two [pinned decoders](JOINT_FLOOR.md)
were tested. Historical priority is unverified.

## Family and exit minima

Use [declared paired plans](paired.py), clean text excluding U+FEFF
and U+FFFD, and a [declared aligned spelling](COUNT_FLOOR.md)
for every JS word. Follow the [pulse entry](PULSE_HEAD.md) from ”
to a pending ·⊥ with no unfinished C++ character at any JS word
end. An optional initial € on byte 80 is allowed. Follow this by
one or more [canonical pulses](pulse.py). End with any exit from
·⊥ to the first simultaneous text and raw alignment, of length
at most 68 JS words, with at most three extra completed C++
characters at any JS word end. The exit may use unfinished C++
characters and changing lead. Within each region we optimize over
inputs. Each pair preserves the Unicode text, raw payload
and correction level through both encodings.

The exit alone has the following sharp lower bounds, charging any
change from the preceding pulse, which ends on 28 in Hanzi.

| JS scalars | Raw bytes | Bits 1–9 | Bits 10–26 | Bits 27–40 |
|---:|---:|---:|---:|---:|
| 53 | 105 | 1,509 | 1,627 | 1,681 |

The 53-scalar example attaining all three bit prices uses 106 bytes.
The same exit text can also use 105 bytes by spelling its first ”
with A1 in Byte mode. Its prices become 1,556 / 1,684 / 1,740.
The [106-byte ending with 35 pulses](out/pulse-finish/short-paired.txt)
gives a separate [39-L](out/pulse-finish/short-previous.png) to
[25-L](out/pulse-finish/short-paired.png) example. Any number of
additional full pulses can also be checked at fixed widths while
relaxing count overflow. This arithmetic does not imply a fitting
symbol beyond version 40.

## Exhausting all short exits

Regenerate the [audited transitions](MULTI_LEAD.md) and exclude
only the twelve Hanzi spellings without a declared aligned copy.
A key consists of the C++ unfinished prefix with assignment and
the ordered queue of completed characters. Ignore terminal mode
and assignment for reachability. Native identities still rotate the
queue. An aligned Byte or packed copy may rotate for one word.
Singleton rotations have no effect on reachability.

The [C++ search](pulse_finish.cpp) takes unit steps, storing exact
keys. Start forward at the empty prefix and queue ·⊥. In reverse
start with the forced [terminal triple](BLOCK_FLOOR.md) already
charged, with the preceding queue 豈 or 姣. Removing a suffix and
restoring the consumed character inverts a move. If the incoming
queue was empty, the inverse requires that nothing remain after
suffix removal. The empty prefix with empty queue is excluded
before the terminal triple.

The 35-word forward and 33-word reverse searches yield 4,632,514
and 3,106,506 keys. Every allowed exit has a meeting key. Cut after
35 words or immediately before the triple if earlier. There are
156 common keys. From these trace back toward each endpoint
while the steps traced plus the minimum distance remaining fit
the corresponding budget. A shorter trace to the same key covers
every continuation of a longer one. This retains 2,527 keys and
9,342 moves between them. Recombination can only enlarge the set
of paths.

Restore all labels, including [singleton rotations](short_lead.py)
and the terminal triple. The retained paths need no packed or
zero-queue step, checked explicitly. There are 18,218 labelled edges.
Keep the adjacent paired label. On every edge add one scalar, its
actual byte length, and the body price plus any mode header
and declaration. Shortest paths separately for these three
quantities give the exit table.

## Bound across the last pulse

As in the entry theorem, X is the wide expanded optimum and Y the
paired price at middle or wide counts. Use the normalized vector
of wide aligned copy costs after each JS word. The first dot of
any pulse has only one declared aligned label, so the vector after
the pulse is independent of the entry. At the end it consists
of Hanzi on 29 at zero excess and Byte on 29 at three bits excess.
The paired label is Hanzi on 28. The exit search starts with
these exact conditions.

On a product edge let x be the aligned increment and y the paired
increment, and set w = 5y − 2x. Including a source and a terminal
the exit product has 86,754 states and 634,346 edges. The
[checker](pulse_finish.py) computes a potential D to the terminal
and verifies on each edge a → b from which completion is possible

    D(a) ≤ w + D(b),    D(terminal) = 0.

Summation proves the exit costs at least 4,816 in this measure
at middle counts, or 5,056 at wide counts. This includes possible
header sharing at the join. Add the first pulse and entry floors
of 1,856 or 2,036 respectively. Every additional pulse costs
216 or 220 paired bits against 540 aligned. The wide aligned
copy upper-bounds X, yielding

    5Y − 2X ≥ 6,672 at middle counts
    5Y − 2X ≥ 7,092 at wide counts.

At narrow counts 871 + 212 − 28 + 1,509 already exceeds 9-L.
The identical [capacity exclusions](PULSE_HEAD.md) therefore
continue to hold for every such exit. This proves the grid records.

## Keeping the residue modulo 216

For exact middle prices, let y be the sum of paired increments,
merging unnecessary openings and relaxing count overflow.
This can only reduce Y. Let x be the sum of aligned increments,
so X ≤ x. For the entry through its first pulse, and separately
for the exit, compute the minimum of 5y − 2x at each value of
y modulo 216. The weight w can be negative. Replace it by

    w + D(b) − D(a) ≥ 0.

Keep the residue along with each product state and use Dijkstra's
algorithm on these nonnegative costs. Each first settled terminal
residue gives its minimum after adding back D(source). All 216
residues occur on each side. Add the two tables over all compatible
residue pairs, including an optional 40-bit euro whose weight is
120. Extra pulses add zero weight and zero residue. This gives
a lower bound G(r) on 5y − 2x for any such plan with residue r.
The replay prints the entire table.

For expanded version a at a fixed level let C be one bit above
capacity at version a − 1. All four preceding versions here have
wide counts. The aligned copy has x ≥ X ≥ C. Thus in residue r
take the least integer at least (2C + G(r)) / 5 congruent to r
modulo 216. Minimize this over r to lower-bound Y.

| Level | C | Bound without residues | Bound with residues | Attaining residue |
|---|---:|---:|---:|---:|
| L | 21,617 | 9,982 | 9,996 | 60 |
| M | 17,729 | 8,426 | 8,439 | 15 |
| Q | 10,833 | 5,668 | 5,680 | 64 |
| H | 8,433 | 4,708 | 4,722 | 186 |

## Reproduction

Run the following in the pinned environment on a little-endian
system with C++20.

```sh
PYTHONPATH=.deps:. python3 -B -u pulse_finish.py
PYTHONPATH=.deps:. python3 -B -u pulse_records.py
```

See the [bound replay](out/replay-pulse-finish.txt) and
[physical replay](out/replay-pulse-records.txt).
The [witness checker](pulse_records.py) verifies family membership
at each word, excludes implicit paths, checks the expanded
[cut prices](cuts.py), and runs the [two-reader search](TRANSFER_FLOOR.md)
in a single window with no required interior cuts. It checks
both readers on each complete PNG. The fixed-input minima use
these independent checks and do not rely on the family restriction.
