# A 196-character text fills all four correction levels

Each paired encoding below **uses every data bit** of its smallest
possible QR Model 2 version for the [pinned readers](JOINT_FLOOR.md).
The first four examples share one 196-character text. They choose
different raw spellings of ℃ after the period. Within every row,
the expanded and paired streams have identical text, raw payload
and correction level.

| Level | Characters | Bytes | Lead-three periods | Versions | Expanded bits | Paired bits |
|---|---:|---:|---:|---:|---:|---:|
| L | 196 | 389 | 1 | 19 → 18 | 5914 | 5768 |
| M | 196 | 388 | 1 | 22 → 21 | 6248 | 5712 |
| Q | 196 | 388 | 1 | 26 → 25 | 5962 | 5744 |
| H | 196 | 388 | 1 | 31 → 30 | 6254 | 5960 |
| H | 301 | 598 | 6 | 39 → 35 | 9498 | 7888 |
| M | 327 | 650 | 8 | 30 → 25 | 10716 | 8000 |
| M | 373 | 742 | 10 | 32 → 27 | 12094 | 9024 |
| L | 196 | 390 | 1 | [19](out/lead-three-exact/dual-previous.png) → [18](out/lead-three-exact/dual-paired.png) | 6360 | 5768 |

The last pair fills **both** capacities exactly. With identical
390 bytes the new encoding saves 592 bits and reduces the grid
from 93×93 to 89×89, a saving of 728 modules.

## Construction

For the short text, delete 噫 and its E0E6 from the
[lead-three head](LEAD_THREE.md). Its first 74 remaining characters
and 145 bytes leave C++ ahead by `·℃℃`. Use the 18-cell body
rotated to this triple. After that one period, index the exit from
zero. At positions 1, 5, 9, 13, 17, 21 and 25, both readers can
return ℃. The default GB2312 spelling is A1E6. For L use UTF-8
E28483 at position 1. For M use Big5 A24A except at 5 and 17,
where Shift JIS 818E works. For Q use 818E at 1 and A24A at 9.
For H use A24A at 1, 5 and 9. Leave all other bytes unchanged.
The three longer examples take other rotations and exits given in
[the checker](lead_three_exact.py).

For the final L pair keep the same 196 scalars. Spell the middle
dot at index 53 as A1A4 in place of B7, so the period begins at
byte offset 146. After the period use GB2312 for ℃ at index 1,
Shift JIS at 5, 21 and 29, and Big5 at 9, 13, 17 and 25. Use Big5
for 宸 at 62 and UTF-8 for 楮 at 67. All indices start at zero.

## Proof and replay

Use the same reader and valid-stream assumptions as the
[forced-cut proof](TRANSFER_FLOOR.md). On each full input the
[JavaScript search](js_floor.js) excludes every no-ECI segmentation.
With any ECI, the undeclared prefix in C++ would have to be Latin-1.
The first byte A1 cannot yield ” in Latin-1. A declaration must
therefore precede the first data segment.

The checker passes the complete text and bytes to `window` with
no proposed internal cuts. It tries every matching C++ declaration
block and all JavaScript segmentations inside each block, keeping
both text positions. The resulting three prices bound all accepted
unpadded streams, even with varying leads. A separate aligned
[cut proof](cuts.py) checks the expanded comparison. Each optimizer
attains its corresponding prices. Comparing every smaller version
with its own width's bound proves the stated minima.

Run `PYTHONPATH=.deps:. python3 -B lead_three_exact.py` in the
pinned environment. It also checks the three-character offset
through each full period in the paired plans and decodes all
sixteen PNGs with both readers. The files in `out/lead-three-exact`
include the inputs and segment traces. These are constructed cases.
The shortest possible complete input, compatibility with other
scanners and historical priority remain open.
