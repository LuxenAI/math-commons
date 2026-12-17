# A sharp QR size limit from 39-L

**25-L is the smallest possible destination from 39-L** in the
[declared native model](NATIVE_CONTEXT.md), with no limit on how
far apart the readers get. The new bound requires 9,453 bits.
Version 24-L holds 9,392. The first example below reaches 25-L.

| Input | Versions | Bits | Grid saved |
|---|---|---|---:|
| [505 cells](NATIVE_BOUNDARY.md) | [39-L](out/native-boundary/L-39-aligned.png) → [25-L](out/native-boundary/L-39-best.png) | 21,617 → 10,145 | 54.26% |
| [525 cells](NATIVE_BOUNDARY.md) | [40-L](out/native-boundary/L-40-aligned.png) → [26-L](out/native-boundary/L-40-best.png) | 22,497 → 10,651 | 53.27% |

For 40-L the minimum is now **25-L or 26-L**. Tracking whether
each reader last emitted · raises the lower bound to 9,797 bits.

Each pair fixes text, raw C++ bytes and correction level. Both
plans declare character sets. The baseline agrees at each boundary.
These synthetic examples pass both pinned readers. Both Java builds
change · to ・. [Automatic controls](NATIVE_BOUNDARY.md#separate-automatic-controls)
use a different declaration rule.

Two new shifts reach a lead of five at [29-L](NATIVE_FIVE.md)
and [26-L](NATIVE_FIVE_MIDDLE.md). Excluding · leaves
[19 candidates](NATIVE_RUN_GRID.md) for a six-version drop.

[Compare 74 reductions](out/qr-reductions.html) · [Integer replay](native_context.py) · [Independent audit](native_context_audit.py)

Historical priority remains unverified.
