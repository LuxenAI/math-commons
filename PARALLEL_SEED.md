# A 12,617-bit example and a 369-bit gap to version 28-L

The [678-scalar input](out/parallel-seed/lift-input.txt) requires
[40-L](out/parallel-seed/lift-old.png) with the earlier optimizer
and [29-L](out/parallel-seed/lift-new.png) with the opt-in optimizer.
Both readers return the same text and level, and zxing-cpp returns
exactly the same 823 bytes. The grid shrinks from 177 × 177 to
133 × 133, saving **43.54%** of its area before the quiet zone.

The unpadded price drops from 22,497 to **12,617 bits**. The saving
is 9,880 bits. This earlier route misses 39-L by one bit. The new
route has 431 bits free in 29-L, but 28-L holds just 12,248 bits.
The exact per-input bound rules out another 369-bit reduction on
this instance under the stated decoder contract.

| Fixed input | Earlier minimum | Marked Byte | Marked Kanji | Local JS lower bound |
|---|---:|---:|---:|---:|
| [686 scalars](out/parallel-seed/pair-input.txt) | 22,902 | 12,809 | 12,802 | 12,723 |
| [685 scalars](out/parallel-seed/short-input.txt) | 22,895 | 12,802 | 12,795 | 12,716 |
| [669 scalars](out/parallel-seed/narrow-input.txt) | 22,497 | 12,698 | 12,691 | 12,596 |
| [687 scalars, 829 bytes](out/parallel-seed/long-input.txt) | 22,521 | 12,691 | 12,684 | 12,596 |
| [680 scalars](out/parallel-seed/trim-input.txt) | 22,515 | 12,687 | 12,680 | 12,589 |
| [687 scalars, 831 bytes](out/parallel-seed/merged-input.txt) | 22,536 | 12,628 | 12,621 | 12,516 |
| [678 scalars, 823 bytes](out/parallel-seed/lift-input.txt) | 22,497 | 12,624 | 12,617 | 12,515 |

These are synthetic inputs. Each row fixes the text, bytes and level
for every encoder. The first two rows happen to have **identical raw bytes**.
The second text replaces the two scalars –ж at zero-based offset 329
with 匁. A raw-byte comparison alone would miss that difference.
The [822-byte example](PARALLEL_LIMIT.md) remains a separate input.
The third and fourth rows share the same local lower bound. Exact pricing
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

For the final five cases, the alternative spelling of the core occupies
91 bytes, down from 94 in the first two cases. The suffix search varied
the spellings of the same 49 characters, including more two-byte options,
then selected matching prefix and suffix paths. The fourth row starts with ط.
Its prefix requires 5,880 bits on the new route, allowing a different
suffix that brings the combined price to 12,684. Replacing two
adjacent branches in its prefix across four generations costs the
same 5,880 bits on the new route. It raises the competing prefix
price by 32 bits, to 12,319, so a different suffix costing just
6,800 bits can now keep the earlier route above 39-L. This gives
the fifth case.

The last two cases come from allowing a pair of adjacent bytes on the
earlier path to change together during the suffix search. The sixth
case combines a 5,864-bit prefix with 6,757 remaining bits. The last
one spends less on the prefix and more on the suffix. The construction
search is heuristic. Each comparison uses the same input throughout.

The [price check](parallel_seed.py) is exhaustive per fixed input
under the [reader model and three event classes](PARALLEL_TEN.md).
It excludes an undeclared stream and prices all three count widths
independently. The two directions agree on [all 63 prices](out/replay-parallel-seed.txt).
The [earlier 31 weights](parallel_extended.json) certify the first
five rows. On each of the final two rows they fall seven bits short.

## A sharp increase in the required weight

The [count method](PARALLEL_COUNTS.md) allows each declaration's JS
output to match anywhere in the target. For each character c, add
its weight times the number of JS copies minus the number of C++
copies on that declaration. Any valid path has the same total text
on both sides, so these charges cancel. Minimizing the adjusted
cost on the relaxed graph gives a lower bound.

Give Cyrillic е (U+0435) weight −7, preserving every other weight.
The [new certificate](parallel_merged.json) now gives the exact
wide price on all 49 fixed pairs. For example the last unweighted
bound of 12,515 rises first to 12,610 and then to 12,617.
The total absolute weight is **191**, up from 184 on the original
[42 inputs](PARALLEL_LIMIT.md).

This increase is necessary in this additive model. Each relaxed path
of cost b and count difference d forces w·d ≥ P − b for any weight
vector w attaining the price P on that input. The checker follows
30 specified paths in the canonical edge ordering and multiplies
their inequalities by the positive integers in the certificate.
The right sides sum to 84,231. The largest absolute coefficient of
any character on the left is 441. Thus 441 times the sum of absolute
weights is at least 84,231, which forces that sum to be at least
191 even for real weights. The displayed integer weights attain it.
The [independent replay](out/replay-parallel-merged.txt) uses integer
arithmetic and needs no optimization library. Historical priority is
unverified.

Both required readers passed all 35 images. Six out of eight tested
reader versions passed the 21 selected comparisons. Java ZXing 2.3.0
and 3.5.3 returned FormatException even for the earlier images.
The [compatibility log](out/replay-reader-seed.txt) covers rendered
matrices. Camera performance is unmeasured.

From the complete project after [dependency setup](PARALLEL_LIMIT.md#replay)
run the following commands.

```sh
python3 -B parallel_seed.py
python3 -B parallel_counts.py --merged
python3 -B parallel_word.py out/parallel-seed/lift-input.txt result.png --level L
```

The optional additional readers require `python3 -B reader_prior.py fetch`
and then `python3 -B reader_prior.py seed`.
