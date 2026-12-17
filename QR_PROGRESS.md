# A sharp QR limit and a larger reduction beyond it

[Compare 56 verified pairs offline](out/qr-reductions.html)

Every comparison here keeps the Unicode text, C++ bytes, error correction
and explicit character-set declarations. The baseline requires both
readers to finish each character at the same byte. The smaller symbol
allows C++ to read ahead before the readers agree again.

**Two characters ahead.** A [576-byte input](out/native-peak/L-area.txt)
drops from 28-L to 24-L, saving **23.27%** of grid area. The
[proof](NATIVE_PEAK.md) rules out larger L savings over all 13,977
eligible native character and byte pairs at that limit. A separate
case goes from 40-L to 35-L. The [shortest version saving](NATIVE_LIMIT.md)
takes 85 cells. All three comparisons passed eight reader builds.

**Three characters ahead.** A [1,012-byte input](out/native-dot/L-input.txt)
drops from 39-L to 25-L, saving **54.26%**. Each twelve-character repeat
needs two assignment changes instead of twelve. This result is sharp
for the [two tested templates](NATIVE_DOT.md). Both Java builds change
the middle dot in both symbols. The pinned C++ and JavaScript readers
recover the exact text.

The lower bounds apply to synthetic inputs under the specified decoder
contract. Area excludes quiet zones. Historical priority remains unverified.
The [earlier automatic-mode comparison](HANZI.md) uses a different rule.
