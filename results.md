# Smaller QR symbols with fixed bytes

**A synthetic payload goes from 392 bits to 222 at level M.** That
takes the grid from 33×33 to 25×25, **42.61% less area**. The final
nonbreaking space is part of the text. Both readers reproduce every
scalar, and zxing-cpp returns the prescribed bytes.

```python
text = 'ط·”Ī§Ļ§ĶввТТ\xa0'
raw = bytes.fromhex('d8b7a1a4a1b1cfa7a6a7d3d2d2c2c2a0')
```

The new [lower bound](BOUND224.md) covers all **207 bit ceilings from
18 to 224** in the two specified grammars. If a pair fits version 2-M
in the expanded grammar, its optimal price is at least its base price
minus **170 bits**. A base price over 392 makes that fit impossible.
The example above hits both limits. A [separate proof](PROJECTION.md)
rules out any cheaper encoding of those same bytes and text under the
broader paired-reader model.

**Short labels also shrink.** These four use halfwidth punctuation
and deliberately mixed encodings. All move from 25×25 to 21×21, a
**29.44%** reduction. Their maximum savings are tight at each level.

| Level | Literal label | Base bits | Optimal bits | Bits saved |
|---|---|---:|---:|---:|
| H | ｢山｣ | 104 | 69 | 35 |
| Q | 駅前･北 | 149 | 103 | 46 |
| M | 東京･大阪 | 186 | 128 | 58 |
| L | 東京｢山｣篇 | 221 | 152 | 69 |

The base and expanded encodings differ
in how they allow implicit Shift JIS and Hanzi. The saving comes from
avoiding repeated charset declarations. The exact [bound and proof](V1.md)
use these rules. A separate [two-reader calculation](PROJECTION.md)
certifies the final prices even when the two decoders split bytes at
different character boundaries.

On a constructed stress test at L, the base uses **22,504 bits** in
version 40. The expanded encoding uses **4,643 bits** in version 16,
reducing grid area by **79.06%**. The construction changes how the same
bytes are divided between Unicode characters. It is deliberately unusual.

Replays cover all 160 version/level pairs, 14,028 fixed-width prices and
7,014 wider reader lower bounds. The PNG checks use clean module centers
for JavaScript and pure-symbol decoding for C++. Camera behavior is
untested. See [reproduction instructions](README.md).

The [six-package review](PRIOR.md) found existing encoders that can
produce some identical symbols. The proof is independently derived.
Historical priority is unverified. The broader proposed envelope for long inputs remains
conditional. This private checkpoint was rebuilt after the earlier
cloud workspace became unavailable.
