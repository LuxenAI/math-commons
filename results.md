# Smaller QR symbols with fixed bytes

**東京｢山｣篇 fits version 1-L at exactly 152 bits.** The base optimizer
needs 221 bits, or version 2-L. That moves the grid from 25×25 to 21×21,
a **29.44%** area reduction. The bytes are `938cbea9a2c9bda3c6aa`.
The punctuation is halfwidth. Neither reader changes the text, and
zxing-cpp returns all ten original bytes.

The strongest new result is a sharp lower bound for **every bit ceiling
from 18 to 152** in the two specified encodings. For example, if the
expanded encoding fits version 1-L, its price is at least the base price
minus 69. A base price above 221 makes a version 1-L result impossible.
Both inequalities are tight on the same input above.

| Level | Literal label | Base bits | Optimal bits | Bits saved |
|---|---|---:|---:|---:|
| H | ｢山｣ | 104 | 69 | 35 |
| Q | 駅前･北 | 149 | 103 | 46 |
| M | 東京･大阪 | 186 | 128 | 58 |
| L | 東京｢山｣篇 | 221 | 152 | 69 |

All four go from version 2 to 1. The base and expanded encodings differ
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

These are independently derived results. Historical priority is
unverified. The broader proposed envelope for long inputs remains
conditional. This private checkpoint was rebuilt after the earlier
cloud workspace became unavailable.
