# 39-L to 20-L with identical text and bytes

[Compare 19 verified pairs offline](out/qr-reductions.html)

The same [984-byte synthetic input](out/core-cycle/L-411.txt) at
level L shrinks from [173 × 173](out/core-cycle/L-411-old.png) to
[97 × 97](out/core-cycle/L-411-new.png). That saves **68.56% of grid
area** before the quiet zone. The best encoding requiring a character-set
declaration needs 21,637 bits. Automatic detection takes 6,881, leaving
seven bits in 20-L. Both pinned readers recovered the text and C++
returned all 984 bytes.

A repeated sequence forces frequent switches with explicit declarations.
Automatic detection lets the same characters share one Hanzi segment.
The [area proof](CORE_CYCLE.md) bounds every qualifying prefix over a
7,115-character alphabet with the specified suffixes. These are sharp
limits in that family.

| Level | Best version change | Area saved |
|---|---|---:|
| L | 39 → 20 | 68.56% |
| M | 38 → 20 | 67.06% |
| Q and H | 37 → 20 | 65.44% |

Separately, only [ten character and byte disagreements](CORE_WORD_BOUNDS.md)
fit 20-H in the declared core model with at most two characters of
lead. Three fit 19-H.

The comparison measures the benefit of allowing automatic detection.
[A reader check](CORE_IMPLICIT.md) found text differences in both
Java releases and @nuintun/qrcode. Camera reliability and
[historical priority](PRIOR.md) remain open.

## Reproduce the main image

After the [pinned setup](CORE_ORDER.md#replay) run

    PYTHONPATH=.deps:. python3 -B core_encode.py out/core-cycle/L-411.txt result.png --level L
