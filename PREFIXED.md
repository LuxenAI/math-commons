# Smaller symbols from an undeclared Latin-1 prefix

The [opt-in encoder](prefixed.py) saves up to **two versions** over
[paired.first](paired.py). It keeps the same Unicode text and
correction level in both readers and the same complete raw bytes
in C++. These synthetic tests use a Latin-1 phrase before a
mixed-mode suffix. The phrase alone is only part of each input.

| Prefix | Level | Previous → new versions | Bits at those versions | Spare | Grid area saved |
|---|---|---|---:|---:|---:|
| crème brûlée | L | [9](out/prefixed/8-L-previous.png) → [8](out/prefixed/8-L-prefixed.png) | 1562 → 1550 | 2 | 14.52% |
| mañana + space | M | [10](out/prefixed/9-M-previous.png) → [9](out/prefixed/9-M-prefixed.png) | 1626 → 1456 | 0 | 13.54% |
| jardín | Q | [13](out/prefixed/12-Q-previous.png) → [12](out/prefixed/12-Q-prefixed.png) | 1656 → 1644 | 4 | 11.26% |
| leçon | H | [15](out/prefixed/14-H-previous.png) → [14](out/prefixed/14-H-prefixed.png) | 1587 → 1575 | 1 | 10.12% |
| crème brûlée au café noir + space | H | [28](out/prefixed/26-H-previous.png) → [26](out/prefixed/26-H-prefixed.png) | 5028 → 4762 | 6 | 12.02% |

At a common count width each pair saves exactly 12 bits.
The extra difference at M and in the last H example comes from
shorter character counts in the smaller versions. In the last
row, the previous plan needs 4,774 bits at 26-H, six above its
4,768-bit capacity. Switching to the larger headers raises that
price to 5,028, four above the 27-H capacity. The new spelling
uses 4,762 bits and fits 26-H. The grid shrinks from 129 × 129 to
121 × 121. The area calculation excludes the quiet zone.

## Use

After [setup](README.md), reproduce the last comparison from its
[saved input](out/prefixed/26-H-prefixed.txt). The first two lines
are the exact text and hexadecimal payload.

```sh
export PYTHONPATH=.deps:.
input=out/prefixed/26-H-prefixed.txt
python3 -B prefixed.py "$(sed -n '1p' "$input")" "$(sed -n '2p' "$input")" result.png --level H
```

In Python use `prefixed.first(text, raw, level)` for the version,
plan and verified PNG. The existing `paired.first` stays available.
Use `prefixed.extension(text, raw, band)` to price only the new
route at one count width. Prices exclude terminator and padding.

## Prefix and suffix

Before the first explicit character-set assignment (ECI), admit
a sequence of Numeric, Alphanumeric and Byte segments containing
at least one non-ASCII character. Require each scalar to be
exactly its one Latin-1 byte. The C++ reader uses Latin-1 before
an explicit ECI. The JavaScript reader guesses each Byte segment
separately. Apply the [guess test](guess.py) at its endpoint,
including after a possible split between adjacent Byte segments.
A later explicit assignment is required.

At every possible prefix end keep the cheapest closed prefix.
For packed segments also keep the cheapest open segment by mode
and packing phase. A Byte run starting at offset i after prefix
price d costs d − 8i + 8j + header at offset j. Check starts in
order of d − 8i. The first passing the guess is cheapest. Retain a
failed start for longer runs, which can change the guess.

Each end j gives a possible new start at which both byte cursors
and both text cursors equal j. Insert that state into the existing
paired search. Its next data segment must open with an explicit
declaration. All later costs depend only on the paired state.
The candidate is compared with the expanded and declared plans.
A reader failure triggers another available route. These proofs
concern minimum grammar prices. The emitted PNG must separately
pass the pinned readers.

## Proof of the 12-bit and two-version limits

Assume clean scalars and the same declared spelling tables as
[the paired model](PAIRED.md). Place assignment 3 before the
implicit prefix, leaving its bytes in Latin-1 and its packed data
unchanged. Coalesce adjacent Byte segments sharing an assignment
and drop a redundant declaration when the suffix starts on 3.
This gives a previous-model plan for at most twelve additional
bits. If the prefix candidate is aligned throughout, the expanded
optimizer can already use it. Otherwise the converted plan is
divergent. The length filter therefore tests its ceiling with
twelve bits added.

For a destination v and capacity B(v), the previous plan fits
v+1 whenever the count fields have the same widths, since every
such capacity step exceeds twelve. At a width change bound the
price P of this converted plan at the old widths by B(v)+12.

* At v = 9, write Q for the price after widening to middle
  fields. Each Byte segment contributes at most 4 to 3Q−4P,
  since it costs at least 20 and gains eight. It is immediately
  preceded by a declaration or a non-Byte segment after merging.
  A declaration contributes −12. A non-Byte opening and its payload
  cost at least 18 and gain two, contributing at most −12. No
  predecessor pays twice. Hence Q ≤ 4P/3.
* At v = 26, a non-Byte segment costs at least 20 and gains two.
  The other fields stay fixed. Thus Q ≤ 11P/10.

At every level these upper bounds fit v+2. Count fields cannot
overflow at a fitting price in their band. The [capacity
check](test_prefixed.py) tests all 156 possible destinations
through version 39. The last pair attains the two-version bound.

## Replay and scope

Run `python3 -B check_prefixed.py` with the environment above.
For each input the [checker](check_prefixed.py) excludes fully
implicit sequences, enumerates every possible first ECI position
and combines the possible JavaScript prefix endings with the
[independent two-position calculation](TRANSFER_FLOOR.md).
It then verifies both prices, smaller grids and the actual PNGs.
See the [log](out/replay-prefixed.txt) and
[additional reader checks](PRIOR.md#decoder-history-and-60-image-test).

The command `python3 -m unittest -v test_prefixed test_paired test_emit`
runs the [regression checks](out/replay-prefixed-tests.txt).
The fixed-width 12-bit and version bounds are for this particular
extension to the previous model. Compatibility with arbitrary
scanners and historical priority remain open.
