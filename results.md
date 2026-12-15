# Smaller QR symbols with fixed bytes

**The sharp maximum area saving is 79.06%** between our two encoder
grammars at fixed error correction. The [proof and table](VERSIONS.md)
give exact minimum versions for 159 of 160 combinations and exact
minimum bit prices for 156. Version 10 reaches 5 at every level.
At L a synthetic example reaches the limit, shrinking from 177×177
to 81×81 modules. It uses **4,643 bits instead of 22,504**, preserving
the same 563 characters and 565 raw payload bytes. The [wide price
bound](LONG_PRICES.md) rules out even one fewer bit in that cell.

**One bit rules out version 4-M.** A [sharp inequality](PRESSURE.md)
uses two base prices for the same input, X at versions 1–9 and Z at
10–26. An expanded spelling with a declared non-strict Hanzi cell
satisfies **50Y ≥ 24X + 88 ceil(X/8) − 18Z + 5,642**.
Combining this with the other cases gives a floor of 513 bits for
version 10-M inputs. Version 4-M holds 512 bits. The minimum expanded
version is therefore 5. At L the [current floor](NARROW_L.md) is 636.
Version 4 holds 640. The [digit bound](NEUTRAL_L.md) excludes Numeric
and Alphanumeric modes throughout the remaining five prices. The smallest
verified [version 10 examples](VER10.md) use 687 bits at L and 554
bits at M. Both fit version 5. The improvements from 726 and 608 bits
use new inputs, with text and bytes fixed within each pair.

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
