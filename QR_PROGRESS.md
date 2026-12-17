# Two ways to shrink a QR grid

[Compare 45 verified pairs offline](out/qr-reductions.html)

**With explicit declarations required on both sides**, a synthetic
[966-byte input](out/native-cycle/L-52.txt) went from 37-L to 33-L.
That saves 2,968 bits and **18.45% of grid area**. The two readers
finish some characters at different byte offsets. This lets a repeated
eight-character pattern use two character-set switches per cycle
instead of eight. A separate 1,110-byte case went from 40-L to 36-L.
All eight tested reader builds passed both pairs.

The [lower bound](NATIVE_CYCLE.md) covers all 491 repetition counts
that could fit across three patterns. It compares the best declared
plan with matching intermediate character boundaries to the best
declared plan requiring only final agreement.

**Allowing automatic decoding** gave larger savings against the best
declared plan. Five repetitions of 漢汉 saved [38.57% at Q](NATIVE_PAIR.md)
across all eight builds. Alternating · and 汉 saved [71.39% at L](HANZI.md)
in the pinned readers. Both Java builds changed · to ・ in both images.

Each comparison fixes text, C++ bytes and error correction. Areas
exclude the quiet zone. Earlier searches already found the tested
smaller plans. The [new exact solver](NATIVE_EXACT.md) certifies the
minimum across all 13,989 shared native cells. Historical priority
remains unverified.
