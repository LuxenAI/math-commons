# Exactly eight steps in the price of a peak-three core

In the [declared clean BMP model](CORE.md), require one standalone
core with largest completed lead three and a whole ECI 20 block
`81 61` at lead one. The lead is the number of completed C++ scalars
minus JS scalars. Allow text and bytes to vary across the search.
For an upper limit R on raw bytes, minimize the unpadded price B at
the character count widths of QR Model 2 versions 10–26.

| Raw limit R | Minimum B | Scalars in witness | Example | Spare bits at 18-H |
|---|---:|---:|---|---:|
| Below 151 | Impossible | | | |
| 151 | 2,566 | 78 | [11-L](out/core-triple-caps/151-L.png) | −62 |
| 152–161 | 2,554 | 78 | [11-L](out/core-triple-caps/152-L.png) | −50 |
| 162–164 | 2,549 | 82 | [11-L](out/core-triple-caps/162-L.png) | −45 |
| 165 | 2,498 | 84 | [18-H](out/core-triple-caps/165-H.png) | 6 |
| 166 | 2,471 | 84 | [18-H](out/core-triple-caps/166-H.png) | 33 |
| 167 | 2,444 | 84 | [18-H](out/core-triple-caps/167-H.png) | 60 |
| 168–173 | 2,429 | 84 | [18-H](out/core-triple-caps/168-H.png) | 75 |
| 174 or above | 2,419 | 87 | [18-H](out/core-triple-caps/174-H.png) | 85 |

Each example uses the first byte count in its interval. Negative
spare bits measure the shortfall. A 164-byte limit leaves **45 bits**
to find before 18-H can fit. Allowing one more byte reduces the minimum
by 51 bits. Forcing Byte at the marked word adds exactly nine bits to
each minimum. The isolated word can be changed both ways without
affecting any neighboring declaration. The [minimum versions](CORE_THREE.md)
11-L, 13-M and 16-Q each need just 151 bytes. Version 18-H needs 165.

## Proof over all lengths

The [byte proof](CORE_TRIPLE_BYTES.md) excludes limits below 151.
The [absolute price floor](CORE_THREE.md) resolves all limits from
174 on. For the remaining limits use the [weighted inequality](CORE_TRIPLE_WEIGHT.md)
B + 12(r − n) ≥ 3,437, where r counts bytes and n counts scalars.
Every n ≥ 90 gives the common lower bound

**B ≥ 3,437 − 12(R − 90).**

This also holds at n = 89 if the approach before the isolated block
reaches three. In that case increase the strict weighted search limit
on the approach to 1,582. With maximum step 80, the forward and reverse
limits 738 and 922 still sum to 1,582 + 80 − 2. There are no flagged
contacts. With 51 for the event and at least 1,816 for the suffix, the
weighted price is at least 3,449, exactly the extra 12 needed at n = 89.

The [length proof](CORE_TRIPLE_LENGTH.md) gives n ≥ 78. For n ≤ 88,
a bridge of at least 37 steps leaves at most 46 steps on the approach.
The 24 + 22 search excludes a peak there. Thus it remains to price
the lengths 78 through 89 with a peak on the bridge. If i and j are
the approach and bridge lengths, then i + j + 5 = n, i ≥ 7 and j ≥ 66.
It follows that i ≤ 18 and j ≤ 77.

Apply the [layered construction](CORE_TRIPLE_CURVE.md) to the bridge
with a 39 + 38 split. It produces 913 compatible cuts and 90,755
layered edges including cuts. Price all admissible splits with the
[byte-aware recurrence](core_triple_weight.py). A cheaper prefix at
equal layer, decoder state, last assignment and mode and raw count
dominates. Keep state and pricing labels across the cut. Restore
the separate endpoints and isolated word. The resulting rows of the
[table](out/core-triple-caps/caps.csv) give a finite minimum no greater
than the common lower bound at each limit through 174. At 164 there
is equality, so the argument permits ties at longer lengths.

The [checker](core_triple_caps.py) verifies the attaining words and
serialized bits and renders each new minimum at L, M, Q and H. Each
PNG passed zxing-cpp 2.3.0 Plain including exact bytes and @zxing/library
0.23.0 under Node 24.22.3. The [controls](out/replay-reader-raw.txt)
include 32 images from this table. Java ZXing 2.3.0 and 3.5.3 replace
∥ with ‖, with another mismatch on the 162-byte input. Historical
priority of these bounds is unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
The distance tables require 1,152 MiB plus transition caches and
auxiliary storage. After the weighted proof, run the following to
regenerate the [log](out/replay-core-triple-caps.txt) and witnesses.

```sh
PYTHONPATH=.deps:. python3 -B core_triple_caps.py
```
