# How small can the grid get?

For 13,977 native Kanji and Hanzi cells, including ·, the [four-character
lead proof](NATIVE_CAPS.md) now rules out all 2,044 version pairs
that could beat these examples in area or version drop.

| Level | Smallest aligned → shifted | Grid area saved |
|---|---:|---:|
| L | 39 → 25 | 54.26% |
| M | 38 → 25 | 52.07% |
| Q | 38 → 26 | 48.74% |
| H | 39 → 28 | 44.40% |

Within each pair, both plans declare character sets and preserve the
same Unicode text, C++ bytes and correction level. The baseline readers
agree at each boundary. C++ can finish up to four characters ahead of
JavaScript in the competitor. Grid areas exclude quiet zones.

Even [without a lead cap](NATIVE_QUEUE_BOUND.md), a 40-L baseline
requires at least **8,051 bits** after optimization. Version 22-L
holds 8,048. Whether the bound is tight remains open.

A [new synthetic example](NATIVE_CLOSE.md) saves **6,992 bits**
from 40-L to [32-L](out/native-odd/best.png). Both pinned readers pass.
Both Java builds change · to ・ in these examples.

[Compare 70 reductions](out/qr-reductions.html) · [Fixed lead](NATIVE_PARITY.md) · [Variable lead](NATIVE_RUNS.md) · [First possible lead of five](NATIVE_FIVE_MIN.md)

The replay checks are reproducible. Historical priority remains unverified.
