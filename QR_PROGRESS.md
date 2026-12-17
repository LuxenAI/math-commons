# The sharp QR grid saving at L is 54.26%

**40-L cannot reach 25-L** in the [declared native model](NATIVE_CARRY.md).
Even with unlimited reader lead it needs at least 10,229 bits.
Version 25-L holds 10,208. A 26-L example closes the version
question. The largest area saving at level L comes from 39-L to
25-L, with a 173 × 173 grid shrinking to 117 × 117.

| Shared input | Grid change | Bits | Area saved |
|---|---|---:|---:|
| [505 cells](out/native-boundary/L-39.txt) | [39-L](out/native-boundary/L-39-aligned.png) → [25-L](out/native-boundary/L-39-best.png) | 21,617 → 10,145 | 54.26% |
| [523 cells](out/native-cut/L-40.txt) | [40-L](out/native-cut/L-40-aligned.png) → [26-L](out/native-cut/L-40-best.png) | 22,507 → 10,475 | 53.27% |
| [377 cells](out/native-cut/M-38.txt) | [38-M](out/native-cut/M-38-aligned.png) → [25-M](out/native-cut/M-38-best.png) | 15,941 → 7,839 | 52.07% |

The [three-character search](NATIVE_CUT.md) settles 52 minimum
bit counts across levels L, M, Q and H when the readers stay
within three completed characters. For 40-L this gives 10,475
bits. Across all leads the minimum lies between 10,229 and 10,475,
a remaining gap of 246 bits.

Every comparison fixes Unicode text, two raw C++ bytes per
character and correction level. Both encodings declare character
sets. The baseline finishes each character at the same byte boundary
in both readers. Both pinned readers returned the exact text and C++
returned the exact bytes. Both Java builds changed · to ・ on these
synthetic inputs. Area excludes the quiet zone.

[Compare 84 reductions](out/qr-reductions.html) · [Proof](NATIVE_CARRY.md) · [Audit](native_carry_audit.py) · [All 52 prices](out/native-cut/prices.csv)

Historical priority remains unverified.
