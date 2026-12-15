# Shorter exits improve three correction-level examples

The following fixed-input pairs improve the [previous two-character
examples](PULSE_EXIT.md) at M, Q and H and tie their grid saving at L.
The inputs differ from the old benchmark family. Within each row the
text, raw bytes, correction level and [two readers](JOINT_FLOOR.md)
are identical. Each version in the table is minimal for its input
under the corresponding model. The area excludes the quiet zone.

| Level | Scalars | Bytes | Expanded → paired | Unpadded bits | Spare | Grid saving |
|---|---:|---:|---|---|---:|---:|
| L | 510 | 1,020 | [39](out/tuned/L-previous.png) → [25](out/tuned/L-paired.png) | 22,064 → 10,184 | 24 | 54.26% |
| M | 414 | 828 | [40](out/tuned/M-previous.png) → [26](out/tuned/M-paired.png) | 17,744 → 8,456 | 40 | 53.27% |
| Q | 259 | 519 | [37](out/tuned/Q-previous.png) → [25](out/tuned/Q-paired.png) | 10,837 → 5,733 | 11 | 49.72% |
| H | 209 | 419 | [37](out/tuned/H-previous.png) → [26](out/tuned/H-paired.png) | 8,524 → 4,744 | 24 | 46.22% |

## Construction and proof

Use the [listed words](tuned.py) with 35, 27, 14 and 10 copies of the
[12-character period](PULSE.md), respectively. The new 56-character
exit starts with a middle dot on 15 that leaves ⊥”¤ pending. The
64-character exit in the earlier family spends eight words moving
around the ring before changing the lead. The new entry also uses
the Big5 Byte spelling A150 for one middle dot.

Q uses an extra 琥 in the head, spelling E7FA in Hanzi just after
the same bytes in Kanji. It also uses UTF-8 for the first 酆 of the
exit. H starts directly at ”. At M the expanded price exceeds
39-M by 16 bits. At Q it exceeds 36-Q by five bits. These small
differences are why the count widths and exact bytes matter.

For each complete input the [JS search](js_floor.js) excludes every
no-ECI path. In the presence of a declaration, C++ would read any
undeclared prefix as Latin-1, which cannot supply the first character.
Hence the [independent two-position search](transfer_floor.py) can
start with a declaration. It examines the entire input in one window,
with no prescribed interior boundaries or lead. The longest feasible
C++ block has 22 bytes. The minimum at each width agrees with the
paired optimizer. The [cut checker](cuts.py) separately certifies the
expanded minima. For each lower version the corresponding price
exceeds capacity. All eight PNGs pass both readers.

Run `PYTHONPATH=.deps:. python3 -B tuned.py` in the pinned environment.
The [replay](out/replay-tuned.txt) includes all widths. The
[Q plan](out/tuned/Q-paired.txt), for example, contains the text,
payload hex and segment list. No global optimality or historical
priority is claimed.
