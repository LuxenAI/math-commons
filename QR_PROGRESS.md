# How small can a declared QR code get?

[Compare 66 pairs offline](out/qr-reductions.html) · [Replay the proof](NATIVE_WINDOWS.md)

An [82-character example](out/native-short/L-first.txt) crosses a QR
capacity boundary by four bits. The aligned reading needs 2,596 bits.
Letting C++ finish up to three characters ahead of JavaScript cuts
that to 2,574, fitting version 11-L. This is the
[shortest possible version saving](NATIVE_SHORT.md) under these rules.

The largest examples give the following **provable maxima**. Each
row uses its own synthetic input. Within each pair the Unicode text,
raw C++ bytes and correction level stay fixed. Both plans declare
character sets. The baseline requires every character boundary to
agree. Grid area excludes quiet zones.

| Level | Versions | Less area |
|---|---|---:|
| [L](out/native-short/L-loop.txt) | 39 → 25 | 54.26% |
| [M](out/native-short/M-loop.txt) | 38 → 25 | 52.07% |
| [Q](out/native-short/Q-loop.txt) | 38 → 26 | 48.74% |
| [H](out/native-short/H-loop.txt) | 39 → 28 | 44.40% |

The proof covers 13,977 eligible Kanji and Hanzi cells. It excludes
all 2,044 better candidate pairs at a lead of at most three.
[Both Java builds](out/replay-hanzi-readers.txt) change · to ・.
All eight builds agree on the [28-L to 24-L example](NATIVE_PEAK.md)
and the [78-cell repeat](NATIVE_PERIOD.md).

[Three computations](out/replay-native-peak-verify.txt) agreed on
66 prices. Historical priority and the optimum with larger leads
remain open.
