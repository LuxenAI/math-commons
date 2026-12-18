# One version smaller on 51,498,657,814 fixed QR pairs

The [shortest peak-four paths](CORE_FOUR_PRICE.md) produce 3,150
texts of 84 scalars. Together they admit **284,338,080,000 distinct
text and byte pairs**. The [direct encoder](core_encode.py) now
recognizes and optimally prices every one under the [two-reader
contract](PROJECTION.md), including against competing encodings
without prescribed peak or word boundaries.

Changing the forced isolated ∥ word from Byte to Kanji saves exactly
nine bits at all relevant widths. It removes one version on **18.11%**
of the pairs. Within each comparison the text, raw bytes and error
correction level stay fixed. These are synthetic inputs.

| Change | Pairs saving one version | Exact fills | Fewest bytes for exact fill | Exact fills at that size |
|---|---:|---:|---:|---:|
| [13-L](out/core-four-all/L-0-byte.png) → [12-L](out/core-four-all/L-0-kanji.png) | 21,715,498,033 | 2,515,953,494 | [160](out/core-four-all/L-0.txt) | 224 |
| [15-M](out/core-four-all/M-0-byte.png) → [14-M](out/core-four-all/M-0-kanji.png) | 12,475,341,485 | 1,462,646,302 | [160](out/core-four-all/M-0.txt) | 1,614 |
| [18-Q](out/core-four-all/Q-0-byte.png) → [17-Q](out/core-four-all/Q-0-kanji.png) | 16,733,715,558 | 1,974,113,397 | [160](out/core-four-all/Q-0.txt) | 1,446 |
| [21-H](out/core-four-all/H-0-byte.png) → [20-H](out/core-four-all/H-0-kanji.png) | 574,102,738 | 47,327,522 | [167](out/core-four-all/H-0.txt) | 64,662 |

The four savings windows are disjoint. All margins from zero through
eight spare bits are attained for each level. The [checker](core_four_all.py)
selects a shortest raw string at each such price and verifies both
images, 72 PNGs in total. The two required readers are zxing-cpp
2.3.0 Plain including exact bytes and @zxing/library 0.23.0 under
Node 24.22.3.

## Proof against competing encodings

Restore both modes at the sign and use the [full parser argument](CORE_TRIPLE_ALL.md)
on every text. The initial 20 bytes exclude implicit and initially
undeclared encoding. Form every C++ declaration with all possible
internal JS segmentations, allowing boundaries to cross the
construction's word boundaries. This yields 209 distinct effective
assignment and raw block combinations, up to eleven bytes long, and
889 distinct JS segment bitstreams. The [alias rules](PROJECTION.md)
apply, including the ISO-8859-1 and ASCII labels at the acute accent.

Trace every surviving choice backward from the target then forward
from the true start. Each graph has 76 reachable declaration states.
All **740,010** surviving block and segment choices factor into the
word table. The event is always its own ECI 20 block at lead one,
with JS ∥ and C++ ‖. Conversely all table combinations are verified
by checking merged JS segments and full C++ runs. Every count fits.
The [Java obstruction](CORE_JAVA.md) applies to the common first nine
words as well.

## Counting without enumeration of every byte string

The [table](core_template4.txt) contains 85 word sets and four groups
of consecutive positions. The numbers of distinct group layouts are
6, 5, 3 and 35. Their product is 3,150. Equality with the complete
set of paths proves that all combinations occur. Distinct byte
alternatives for each word are prefix-free. With text fixed, a raw
string therefore determines the selected byte alternative at each
position. Different labels for the same bytes are priced together.

Every variable word has two fixed neighbors. Minimize the cost
including both adjacent transitions and convolve raw sizes and
minimum costs. Each group has fixed first and last words, so adjust
the first declaration and header using the preceding group's last
label. The independent counts are **83 × 10,000 × 61 × 5,616**.
The [5,084 buckets](out/core-four-all/prices.csv) have middle prices
from 2,760 to 3,167. No input fits at narrow widths. All fit below
version 27.

For raw lengths 159 through 177, the exact minima in bits are

| Raw bytes | 159 | 160 | 161 | 162 | 163 | 164 | 165 | 166 | 167 | 168 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bits | 2,802 | 2,789 | 2,785 | 2,772 | 2,768 | 2,764 | 2,763 | 2,762 | 2,761 | 2,760 |

| Raw bytes | 169 | 170 | 171 | 172 | 173 | 174 | 175 | 176 | 177 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bits | 2,768 | 2,785 | 2,802 | 2,819 | 2,836 | 2,856 | 2,876 | 2,896 | 2,951 |

At 159 bytes there are 6,196 pairs. All byte-count claims in this
note concern the 84-scalar family. Historical priority is unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). After verifying the
shortest graph, regenerate the [census and example log](out/replay-core-four-all.txt)
and test the encoder.

```sh
export PYTHONPATH=.deps:.
python3 -B core_four_all.py
python3 -B -m unittest test_core_four
python3 -B core_encode.py out/core-four-all/H-0.txt result.png --level H
```
