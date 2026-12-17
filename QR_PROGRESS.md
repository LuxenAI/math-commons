# How small can a declared QR code get?

[Compare 69 pairs offline](out/qr-reductions.html) · [Proofs and replay](CORE_FAMILY.md)

A [570-cell input](out/native-tuned/input.txt) went from **40-L to 35-L**.
That cuts 22,502 bits to 18,262 and saves **21.32%** of grid area.
All eight reader builds recovered the text. All tested C++ builds
also matched the exact bytes. A [second input](NATIVE_TUNED.md)
saves **21.99%** at 30-L to 26-L. These are synthetic examples.

Both plans declare character sets and keep the same correction
level. The baseline makes both readers finish each character at
the same byte offset. The smaller plan lets one reader get ahead,
then requires agreement at the end.

* Across all 13,989 shared native cells, that [departure and return](NATIVE_MINIMUM.md)
  first becomes possible at **67 cells**, with no lead cap.
* On the 13,976 cells with standard aligned pages, the
  [unrestricted ceiling](NATIVE_UNBOUNDED.md) is **six versions**.
  Five are attained. Six remains open.
* Including the middle dot and allowing a four-character lead, the
  [first reductions](NATIVE_FOUR83.md) take **82, 84, 83 and 84 cells**
  at L, M, Q and H. The [39-L to 25-L result](NATIVE_FOUR.md)
  saves **54.26%**. A 40-L to 25-L reduction fails by at least one bit.
  Both Java builds change the middle dot in these examples.

[Three solvers](out/replay-native-peak-verify.txt) agreed on 78 prices.
[Priority](NATIVE_TUNED.md#prior-implementation-check) remains unverified.
