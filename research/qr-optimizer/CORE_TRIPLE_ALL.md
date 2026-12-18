# Exact prices for 257,298,363 fixed QR inputs

Fix [this 84-scalar text](core_three_84.txt) and take the
[raw strings](CORE_THREE_RAW.md) given by its 13 variable positions.
For **every** pair, the [direct encoder](core_encode.py) attains the
minimum unpadded QR Model 2 cost under the [two-reader contract](PROJECTION.md).
A competitor may change declarations, segment boundaries and modes
without following the word table or any prescribed lead history.
The two readers must recover the text and level, and zxing-cpp must
also return the exact bytes for that pair.

A whole ECI 20 block containing `81 61` is forced at position eight,
counting from zero. JS reads ∥ and C++ reads ‖ one position ahead.
Using Kanji there instead of Byte saves nine bits at the actual
version widths. It removes one version on **32,498,414 distinct pairs**
(12.63%). The inputs are synthetic. This fraction has no sampling
interpretation for general QR codes.

| Byte → Kanji | Pairs saving one version | Exact fills | Fewest bytes for exact fill | Pairs at that size filling exactly |
|---|---:|---:|---:|---:|
| [12-L](out/core-triple-all/11-L-byte.png) → [11-L](out/core-triple-all/11-L-kanji.png) | 1,168,172 | 146,589 | 164 | 2,106 |
| [14-M](out/core-triple-all/13-M-byte.png) → [13-M](out/core-triple-all/13-M-kanji.png) | 10,596,371 | 1,261,451 | 162 | 972 |
| [17-Q](out/core-triple-all/16-Q-byte.png) → [16-Q](out/core-triple-all/16-Q-kanji.png) | 1,547,597 | 191,242 | 164 | 4,050 |
| [19-H](out/core-triple-all/18-H-byte.png) → [18-H](out/core-triple-all/18-H-kanji.png) | 16,422 | 2,217 | 165 | 54 |
| [20-H](out/core-triple-all/19-H-byte.png) → [19-H](out/core-triple-all/19-H-kanji.png) | 19,316,441 | 2,263,332 | 163 | 7,290 |

The only overlap is 146,589 pairs saving a version at L and Q.
These all cost 2,592 bits with Kanji and 2,601 with Byte. Thus
32,645,003 level-and-input comparisons save a version. The last
two columns apply only to this fixed text and these raw strings.

## Excluding cheaper paths

Use the [whole-block parser](core_family.py) from the
[64-scalar proof](CORE_FAMILY.md#excluding-other-paths). Restore both
modes at the marked word before generating any graphs.

1. All inputs have the same first 20 bytes. Without ECI, even allowing
   C++ an independent choice of all possible guesses and native pages
   at every scalar gives no path past byte 16. With any ECI, the
   opening character rules out an initial Latin-1 byte. The stream
   must start with a declaration after deleting empty operations.
2. At a raw vertex keep the next word index and any remaining bytes
   of a word already selected. Read every one-to-four-byte C++ scalar
   on every effective assignment, crossing word boundaries freely.
   Prune dead suffixes and concatenate all same-assignment runs.
   Check whole-block conversion against the target. There are 182
   distinct assignment and byte combinations, up to 12 bytes long.
3. Try all internal splits and modes, including extra native values
   as a relaxation. Check 788 distinct segment bitstreams through the
   [JS parser](parallel_reverse.js). Propagate the JS position back
   from the complete text independently of the raw and C++ indices.
   Then traverse only live choices reachable from the true start.
   This leaves 79 states and 526 block and segment choices.
4. Every surviving block begins and ends at a word boundary with
   index equal to the JS position. Each individual segment can be
   factored into table words on its assignment and mode. The sign
   occurs only in its own block at the required lead with exactly
   the two stated mode choices. Conversely, the checker validates
   all table paths by merging matching labels and checking the
   resulting JS segments and C++ runs. Even 3 × 84 fits a narrow
   Byte count. Extra cuts or redundant declarations cannot lower
   the cost.

Consequently the first nine words have exactly the alternatives of
the [Java prefix obstruction](CORE_JAVA.md). The same 192 prefix
tests exclude Java ZXing 2.3.0 or 3.5.3 on the tested OpenJDK 21 as
an additional required reader on **every pair** in this family.

## Counting and replay

Each variable position has fixed neighbors. Append its following
word before testing that distinct raw alternatives are prefix-free.
This gives 7⁶ × 3⁷ distinct strings, with lengths from 162 to 181.
Optimize each variable position including both adjacent label
changes, grouping choices by bytes. Convolve lengths and the three
width prices jointly. The resulting [15,418 buckets](out/core-triple-all/prices.csv)
agree with the independent single-band recurrence in all three
projections. The narrow price is at least 2,302, above 9-L capacity.
The middle prices range from 2,429 to 2,899, so all relevant
[versions](out/core-triple-all/versions.csv) use middle widths.

The [checker](core_triple_all.py) renders the ten linked PNGs and
checks both readers. The counts follow from the graph proof, with
images serving as examples. See the [log](out/replay-core-triple-all.txt)
and [additional reader controls](out/replay-reader-raw.txt).
Use the [pinned setup](CORE_ORDER.md#replay) and run

```sh
export PYTHONPATH=.deps:.
python3 -B core_triple_all.py
python3 -B core_encode.py out/core-triple-all/18-H.txt result.png --level H
```
