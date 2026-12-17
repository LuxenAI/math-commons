# A 12,597-bit encoding with fixed text and bytes

The [684-scalar input](out/parallel-seam/yen-input.txt) fits
[29-L](out/parallel-seam/yen-new.png) in the opt-in encoder.
The [earlier optimizer](prefixed.py) needs
[40-L](out/parallel-seam/yen-old.png). Both preserve the same
828 bytes, Unicode text and correction level L under the
[two-reader contract](PROJECTION.md). The 177 × 177 grid becomes
133 × 133, saving **43.54%** of its area excluding the quiet zone.

| Synthetic input | Earlier | Special Byte | Special Kanji | Bits above 28-L |
|---|---:|---:|---:|---:|
| [Prior 829 bytes](PARALLEL_SEED.md) | 22,520 | 12,612 | 12,605 | 357 |
| [685 scalars, 828 bytes](out/parallel-seam/seam-input.txt) | 22,519 | 12,607 | 12,600 | 352 |
| [684 scalars, 828 bytes](out/parallel-seam/yen-input.txt) | 22,512 | 12,604 | **12,597** | **349** |

The final price is eight bits below the prior example **on a different
input**. Each row holds its own input fixed. The last pair saves
9,915 bits between optimizers. Version 39-L holds 22,496 bits,
29-L holds 13,048 and 28-L holds 12,248. The last row exceeds the
first capacity by 16 bits on the earlier route. Both new cases fit
29-L and neither can fit 28-L under the full model.

## Why the boundary matters

Each step of the construction picks a scalar with two spellings and
updates the unmatched tail of the longer byte sequence. Paths reaching
the same tail can exchange continuations. Retain several possible
last assignments, even when the prices before the boundary match.
This matters when the next word can share the last Byte segment.

In both new examples, the first 366 characters end in ل؛¥. The
last two raw bytes there are `BA A5` under ECI 24 on both routes.
The next word starts ECI 15. The earlier spelling has used 460 bytes,
while the new spelling has used 366. The 94-byte difference is exactly
the first spelling of the 49-character core. An assumed 32-bit
discount for continuing a wide Byte segment at that boundary would
incorrectly move the earlier totals below the 40-L threshold.

| Pair | Route | Prefix | Remainder | Sum |
|---|---|---:|---:|---:|
| 685 | Earlier | 12,087 | 10,432 | 22,519 |
| 685 | Kanji | 5,840 | 6,760 | 12,600 |
| 684 | Earlier | 12,119 | 10,393 | 22,512 |
| 684 | Kanji | 5,840 | 6,757 | 12,597 |

The [checker](parallel_seam.py) reconstructs each input from
[the two spellings](parallel_seam.json). It confirms the exact bit
sequence on each side of the boundary. A prefix costing 32 more bits
on the earlier route at the same new price allows a cheaper suffix.
The construction search is heuristic. These prices do not bound the
best possible input from a different search.

## Independent lower bounds

Use the [three classes](PARALLEL_TEN.md) defined by the isolated
ECI 20 `81 61` block. Exclude implicit encoding, enumerate all
C++ declaration runs and all possible JS segmentations, and keep
their two text positions independently. The forward and reverse
parsers agree on [18 exact prices](out/replay-parallel-seam.txt)
across both inputs, all three width bands and all three classes.
Both small-width bands exceed their last version capacities. An
independent [count certificate](PARALLEL_WEIGHTS.md) gives the same
unrestricted wide minima and a sharp bound on the size of its weights.

Both required readers passed all ten rendered images. Four
[additional reader versions](out/replay-reader-seam.txt) passed
the six selected images, while Java ZXing 2.3.0 and 3.5.3 returned
FormatException. Camera performance is unmeasured.

Use the [pinned setup](PARALLEL_LIMIT.md#replay) and run

```sh
export PYTHONPATH=.deps:.
python3 -B parallel_seam.py
python3 -B parallel_weights.py
python3 -B parallel_word.py out/parallel-seam/yen-input.txt result.png --level L
```
