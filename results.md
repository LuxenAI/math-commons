# Smaller QR symbols with fixed bytes

**All 160 minimum grid sizes are determined** for the two encoder
grammars, across 40 starting versions and four correction levels.
The [table](VERSIONS.md) also gives exact unpadded bit minima in 156
cases. The four remaining bit counts start from version 10.

**Version 10-L cannot shrink below version 5.** Its expanded
[price floor](NARROW_L.md) is 641 bits. Version 4-L holds 640. The
proof combines a [bound from two adjacent bytes](PAIR_L.md) with the
[digit calculation](NEUTRAL_L.md) and checks 4,203 arithmetic profiles.
At M the [two-width inequality](PRESSURE.md) first excluded version 4
by one bit. A [further check](NARROW_MORE.md) raised the M and Q
lower bounds by 12 bits each. At H, [accounting for both ends](NARROW_HIGH.md)
raises the lower bound from 326 to 336 bits.

**A [sharp bound on header growth](WIDTHS.md) lifts the M, Q and H
floors again.** It predicts a rise of at least 120 bits for a test
message with 24 runs and 12 native-eligible words. The measured rise
is exactly 120, from 828 to 948. The proof eliminates another three
possible prices at M and Q and four at H, without changing grid sizes.

| Level | Version 4 capacity | Lower bound | Smallest verified example | Earlier example |
|---|---:|---:|---:|---:|
| L | 640 | 641 | 687 | 726 |
| M | 512 | 528 | 554 | 608 |
| Q | 384 | 426 | 463 | 494 |
| H | 288 | 340 | 354 | 363 |

The [new examples](VER10.md) have different payloads from the earlier
ones. Each comparison preserves the full text, the concatenated raw
bytes and the correction level. Both pinned readers return the text
and level. The C++ reader also checks the raw bytes. Each example goes
from 57×57 to 37×37 modules. Its own optimized price is certified.
Historical priority for the bounds remains unverified.

**The sharp maximum area saving is 79.06%.** At L a synthetic example
reaches this limit, shrinking from 177×177 to 81×81 modules. It uses
**4,643 bits instead of 22,504**, preserving 563 characters and 565 raw
payload bytes. The [wide price bound](LONG_PRICES.md) rules out even
one fewer bit in that cell.

**A 1,848-bit input fits in 577 bits at correction level L.**
It moves from version 9 to version 4. That cuts the grid from 53×53 to
33×33, saving **61.23%** of the area. This is a synthetic stress test.

The [new lower bound](STAIRCASE.md) predicts the result exactly.
For an optimal base price X of at least 969 at narrow count widths,
the expanded price is at least **8 ceil((X + 8) / 32) + 113**.
Every step has a matching construction in the fixed-width model.
The formula continues to give a lower bound when wider headers
are required. It uses the specified base optimizer for the same
Unicode text and prescribed raw bytes.

The [shorter-input proof](BOUND352.md) also gives an exact example.
At level M a 928-bit input fits in 350 bits, moving from 45×45 to 29×29
modules. For base prices from 267 to 1,004 the expanded price is at
least **ceil((X + 472) / 4)** bits.

**Another synthetic payload drops from 584 bits to 270 at level L.**
That takes the grid from 33×33 to 25×25, **42.61% less area**. Both
readers reproduce every scalar and zxing-cpp returns all 22 original bytes.
At level H the same payload goes from 49×49 to 33×33, **54.64% less area**.

```python
text = 'ط·”Ī§Ю§о§ю§ўББССџяя'
raw = bytes.fromhex('d8b7a1a4a1b1cea7dea7eea7fea7a2c1c1d1d19fffff')
```

At [version 2-L](BOUND272.md), the
optimal expanded price is at least the optimal base price minus **314
bits**. A base price over 584 makes that fit impossible. Both limits
are tight on the example above. At [version 2-M](BOUND224.md) the
corresponding limits are **170 bits saved and 392 base bits**.

A [separate fixed-input proof](PROJECTION.md) excludes any cheaper
encoding of the example under the broader paired-reader model.
These figures compare under fixed text and bytes. They do not estimate
savings for arbitrary URLs or ordinary QR applications.

**Short labels also shrink.** These four use halfwidth punctuation
and deliberately mixed encodings. All move from 25×25 to 21×21, a
**29.44%** reduction. Their maximum savings are tight at each level.

| Level | Literal label | Base bits | Optimal bits | Bits saved |
|---|---|---:|---:|---:|
| H | ｢山｣ | 104 | 69 | 35 |
| Q | 駅前･北 | 149 | 103 | 46 |
| M | 東京･大阪 | 186 | 128 | 58 |
| L | 東京｢山｣篇 | 221 | 152 | 69 |

The base and expanded encodings differ in how they allow implicit Shift JIS and Hanzi. The saving comes from
avoiding repeated charset declarations. The exact [bound and proof](V1.md)
use these rules. A separate [two-reader calculation](PROJECTION.md)
certifies the final prices even when the two decoders split bytes at
different character boundaries.

Replays cover all 160 version/level pairs, 14,028 fixed-width prices and
7,014 wider reader lower bounds. The PNG checks use clean module centers
for JavaScript and pure-symbol decoding for C++. Camera behavior is
untested. See [reproduction instructions](README.md).

The [six-package review](PRIOR.md) found existing encoders that can
produce some identical symbols. The proof is independently derived.
Historical priority is unverified. This private checkpoint was rebuilt after the earlier
cloud workspace became unavailable.
