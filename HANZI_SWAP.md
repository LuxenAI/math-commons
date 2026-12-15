# A 460-bit version 5-Q encoding with a version 10-Q base

Placing ordinary Hanzi **before** shared Hanzi gives a new input at the
version 9/10 boundary. Its expanded price improves the earlier
[463-bit upper bound](v10_qh.py) by three bits. These are different test
inputs. Within each base/expanded comparison the Unicode text, raw bytes
and correction level stay identical under the [two-reader contract](README.md).

## The fixed input

Read the four rows in order. Each begins with one ECI declaration.
The payload concatenates the bytes in the last column without separators.

| ECI | Mode | Text | Payload in hex |
|---:|---|---|---|
| 15 | Byte | ”±±”Ą”Ø””±Ø”Ø”” | A1B1B1A1C0A1A8A1A1B1A8A1A8A1A1 |
| 29 | Hanzi | 镭”亍薄镭∝×±亍刈必 | C0D8A1B1D8A1B1A1C0D8A1D8A1C1A1C0D8A1D8D7B1D8 |
| 30 | Shared Hanzi | · | A1A4 |
| 26 | Byte | ±ط±رџ | C2B1D8B7C2B1D8B1D19F |

The two Byte and two Hanzi openings, including declarations, cost
104 bits. Fifteen singleton bytes, twelve Hanzi cells and ten UTF-8
bytes cost 120 + 156 + 80 bits. The total is **460** before padding.

## How the byte boundaries move

The first expanded scalar is ” with payload A1. The base uses the same
scalar in strict Hanzi with bytes A1 B1. After all fifteen singletons
the base has consumed eight more bytes than the expanded plan. These
bytes are C0 D8 A1 B1 D8 A1 B1 A1, the first four ordinary Hanzi cells.

Immediately before the middle dot the base lead is A1 A4 C2 B1 D8.
The expanded plan emits A1 A4 while the base emits B7. This leaves
C2 B1 D8 B7, which the final five scalars absorb. The
[reverse residual obstruction](REVERSE_HANZI.md) assumes shared Hanzi
immediately after the single-byte segment. Here eleven ordinary Hanzi
cells come between them.

The construction search worked backwards from exact alignment at
the end of the UTF-8 segment. It matched suffixes of possible base
words, tracked the pending bytes through both Hanzi segments and used
adjacent-byte constraints to filter potential single-byte pages.
The search was heuristic. Verification uses only the resulting data.

## Independent checks

Run `PYTHONPATH=.deps:. python3 -B hanzi_swap.py` in this directory.
The [cuts certificate](cuts.py) and exact solver agree on **1,062**
base bits at narrow widths and **1,230** at middle widths. Version
9-Q holds 1,056 bits and 10-Q holds 1,232. The expanded plan matches
the independent [projection bound](PROJECTION.md) of 460 bits.
Version 4-Q holds 384 bits and 5-Q holds 496.

Both readers check the generated `out/swap/Q-base.png` and
`out/swap/Q-expanded.png`. The side shrinks from 57 to 37 modules.
This certifies the fixed-input prices and an upper bound on the
minimum across inputs with a version 10-Q base.

The [four-segment proof](SWAP_PRICE.md) now excludes every price
below 460 for this order at Q, even with initial or final alignment,
ASCII in the Byte segments and extra ASCII-only segments at both ends.
The [Java comparison](PRIOR.md) checks the difference between
preserving the text alone and preserving every payload byte.
