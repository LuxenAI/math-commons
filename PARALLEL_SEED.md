# A 12,684-bit example and a 436-bit gap to version 28-L

The [687-scalar example](out/parallel-seed/long-input.txt) requires
[40-L](out/parallel-seed/long-old.png) with the earlier optimizer
and [29-L](out/parallel-seed/long-new.png) with the opt-in optimizer.
The grid shrinks from 177 × 177 to 133 × 133, saving 43.54% of
its area. Both images return the same text on both pinned readers
and the exact same 829 raw bytes in zxing-cpp. The new minimum
is **12,684 bits**, leaving 364 free at 29-L. It exceeds the 28-L
capacity of 12,248 by 436 bits. The saving on this input is 9,837 bits.
A different 814-byte example misses 39-L by one bit on its earlier
route, and misses 28-L by 443 bits on its new route.

| Fixed input | Earlier minimum | Marked Byte | Marked Kanji | Local JS lower bound |
|---|---:|---:|---:|---:|
| [686 scalars](out/parallel-seed/pair-input.txt) | 22,902 | 12,809 | 12,802 | 12,723 |
| [685 scalars](out/parallel-seed/short-input.txt) | 22,895 | 12,802 | 12,795 | 12,716 |
| [669 scalars](out/parallel-seed/narrow-input.txt) | 22,497 | 12,698 | 12,691 | 12,596 |
| [687 scalars](out/parallel-seed/long-input.txt) | 22,521 | 12,691 | 12,684 | 12,596 |

These are synthetic inputs. Each row fixes the text, bytes and level
for every encoder. The first two rows happen to have **identical raw bytes**.
The second text replaces the two scalars –ж at zero-based offset 329
with 匁. A raw-byte comparison alone would miss that difference.
The [822-byte example](PARALLEL_LIMIT.md) remains a separate input.
The final two rows share the same local lower bound. Exact pricing
distinguishes them by seven bits.

## Construction and check

The [earlier search](PARALLEL_ELEVEN.md) used ط as the first scalar.
Allowing the Arabic letter ظ (U+0638) instead gives the competing
spellings `D8` under ECI 8 and `D8 B8` under ECI 26. Thus the first
unmatched byte can be `B8`. Start with that byte and search trees
whose successive steps consume one short spelling and append the
longer spelling of the same character. Recombine derivations of the
same target interval, retaining alternatives that allow adjacent words
to share a mode or assignment. After joining the two sides to the
49-scalar core, replacing two neighboring words by an alternative
spelling gave the second input.

For the third and fourth cases, the alternative spelling of the core occupies
91 bytes, down from 94 in the first two cases. The suffix search varied
the spellings of the same 49 characters, including more two-byte options,
then selected matching prefix and suffix paths. The fourth row starts with ط.
Its prefix requires 5,880 bits on the new route, allowing a different
suffix that brings the combined price to 12,684. The construction search is heuristic.

The [price check](parallel_seed.py) is exhaustive per fixed input
under the [reader model and three event classes](PARALLEL_TEN.md).
It excludes an undeclared stream and prices all three count widths
independently. The two directions agree on [all 36 prices](out/replay-parallel-seed.txt).
All four inputs also pass the same 31-weight [certificate](parallel_extended.json).
It now attains 46 wide prices in total, including the 42 from the
[earlier replay](out/replay-parallel-extended.txt). The existing
27-path proof still forces minimum total absolute weight 184.
No priority claim has been established.

Both required readers passed all 20 images. Six out of eight tested
reader versions passed the twelve selected comparisons. Java ZXing 2.3.0
and 3.5.3 returned FormatException even for the earlier images.
The [compatibility log](out/replay-reader-seed.txt) covers rendered
matrices. Camera performance is unmeasured.

From the complete project after [dependency setup](PARALLEL_LIMIT.md#replay)
run the following commands.

```sh
python3 -B parallel_seed.py
python3 -B parallel_counts.py --extended
python3 -B parallel_word.py out/parallel-seed/long-input.txt result.png --level L
```

The optional additional readers require `python3 -B reader_prior.py fetch`
and then `python3 -B reader_prior.py seed`.
