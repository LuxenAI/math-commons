# Ten versions smaller with fixed text and bytes

The [eleven-version reduction](PARALLEL_ELEVEN.md) takes a synthetic
820-byte input from [40-L](out/parallel-eleven/light-old.png) to
[29-L](out/parallel-eleven/light-new.png). The new grid uses 43.54%
less area. A shared lower bound certifies exact bit prices for 30 inputs.

A synthetic [810-byte input](out/parallel-ten/fill-input.txt) goes from
[40-L](out/parallel-ten/fill-old.png) to [30-L](out/parallel-ten/fill-new.png).
The grid shrinks from 177 × 177 to 137 × 137, saving **40.09%** of the
area excluding the quiet zone. The two required readers recover all 671
Unicode scalars and level L. The C++ reader also returns every prescribed
byte in order.

The baseline is the [earlier fixed-payload optimizer](prefixed.py).
The [experimental encoder](parallel_word.py) already permits the extra
Kanji spelling. The new results are constructions and lower bounds for
fresh inputs. The [previous 780-byte test](PARALLEL_WORD.md) still
requires 32-L. Neither construction shortens an arbitrary URL.

| Fixed input | Earlier minimum | Best with the special Byte block | Best with the special Kanji block |
|---|---:|---:|---:|
| [807 bytes](out/parallel-ten/first-input.txt) | 22,513 | 13,700 | **13,693** |
| [810 bytes](out/parallel-ten/fill-input.txt) | 22,497 | 13,887 | **13,880** |
| [816 bytes](out/parallel-ten/edge-input.txt) | 22,497 | 13,881 | **13,874** |
| [815 bytes](out/parallel-nine/fill-input.txt) | 22,497 | 14,751 | **14,744** |
| [780 bytes](out/parallel-word/input.txt) | 22,512 | 15,265 | **15,258** |

Each row holds the full text, bytes and level fixed. Prices are unpadded
bits including declarations, modes and counts for versions 27 through 40.
The first three rows require 30-L with the Kanji block. The fourth needs
31-L. All rows need 40-L with the earlier optimizer.

## Why 8,617 bits is sharp

The highest capacity below 40-L is 22,496 bits at 39-L. At 30-L
the capacity is 13,880 bits. Both versions use the same count widths.
If the earlier minimum demands 40-L and the new plan fits 30-L,
the saving must be at least **22,497 − 13,880 = 8,617 bits**.
The 810-byte row meets both endpoints. For 31-L the corresponding
minimum is **7,753 bits**, attained by the 815-byte row.

The capacity calculation is elementary. What requires a certificate
is that each earlier minimum really excludes every smaller version
and that the new minimum holds even outside the optimizer's spelling
tables. The 810-byte witness uses [242 data segments](out/parallel-ten/fill-kanji.txt)
compared with [506](out/parallel-ten/fill-without.txt). The earlier
[projection](PROJECTION.md) alone bounds its price at 13,767 bits.
The two-reader calculation raises that bound to exactly 13,880.

## Why the last seven bits matter

Under ECI 20 the C++ reader returns ‖ (U+2016) for bytes 81 61.
JavaScript returns ∥ (U+2225) in Byte and Kanji modes. In the
special block C++ has already emitted ∥ and is one scalar ahead.
JavaScript catches up later. The complete texts agree. Encoding
this pair in isolation fails the two-reader requirement.

After removing empty data segments and declarations governing zero
bytes, mark an ECI 20 block only when it consists of one segment
containing exactly 81 61, has the stated one-scalar lead and emits
the two indicated characters. All other uses of these bytes remain
available in the unmarked class. The raw pair occurs once per input.
The minimum without the marked block equals the earlier optimizer's
price on every tested input. This equality is checked per input.

Switching the marked segment between Byte and Kanji leaves its
declaration, both outputs and all neighboring segments unchanged.
In the wide band Byte costs 20 + 16 bits and Kanji costs 16 + 13 bits.
The substitution works in both directions, so the class minima differ
by exactly seven bits. The analogous gaps in the first two bands
are three and nine bits.

At capacity C the mode switch crosses a version boundary exactly
when the Kanji price K satisfies K ≤ C < K + 7. Thus there are
seven integer possibilities. **All seven occur at both boundaries**,
each with an earlier minimum of 22,497 bits.

| Version | Kanji prices attained | Byte prices attained | Byte version |
|---|---:|---:|---:|
| [30-L](out/parallel-ten/prices.json) | 13,874–13,880 | 13,881–13,887 | 31-L |
| [31-L](out/parallel-nine/prices.json) | 14,738–14,744 | 14,745–14,751 | 32-L |

For the [816-byte case](out/parallel-ten/edge-input.txt) the earlier
route misses 39-L by one bit and the [Byte route](out/parallel-ten/edge-byte.png)
misses 30-L by one bit. Every successful 30-L encoding in the stated
model must use the marked Kanji block.

## Construction

The [49-scalar middle](PARALLEL_WORD.md) has two spellings A and B.
The raw payload contains both in order, between strings Y and Z.
The earlier path reads YA, then B, then Z. The new path reads Y,
then A, then BZ. The two readings of the prefix give identical text,
as do the two readings of the suffix. Short inserts and final digits
adjust the prices without changing either comparison.

To find Y, start with D8 B7 versus D8 for ط. Replace the pending B7
with a longer spelling of a character that can also consume B7.
Repeat on the first pending byte, appending each replacement to the
end, until the queue equals A. Apply the same construction in reverse
on the right, allowing different B spellings. Search trees with leaves
at adjacent depths allow a partial last round. We rewrote small subtrees
while preserving their output bytes and favored longer shared runs of
one ECI assignment in the new reading. This search is heuristic.
The [saved inputs](parallel_ten.json) make the proofs independent
of how the examples were found.

## Lower-bound proof

Fix the requested text and C++ raw payload. Use one clean Model 2
symbol, Numeric, Alphanumeric, Byte, Kanji, subset-1 Hanzi and ECI,
with valid pair ranges. Exclude FNC1, structured append, normalization,
malformed streams and image artifacts. Use zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0 in Node 24.22.3.

1. The [implicit pass](js_floor.js) tries every segment endpoint
   using the installed JavaScript guessing rules. No stream without
   ECI reaches both requested endpoints. With any ECI, the C++ prefix
   before the first declaration would be Latin-1. D8 cannot then
   yield the requested initial ط. The first data must be declared.
2. At every raw offset and C++ text offset, give the next scalar
   a free choice of effective assignment. Enumerate lengths one
   through four with the [pinned converter](source_eci.py). These
   codecs are stateless, and the inputs exclude replacement characters
   and BOMs. Remove states with no completion. This graph contains
   every possible declaration boundary.
3. From each remaining vertex, try every nonempty run on one
   assignment. Check C++ conversion of the entire run. Charge at
   least 12 bits per declaration. Aliases 0, 1 and 170 can be relaxed
   to 2, 3 and 27. Try every segmentation inside each run, even
   cuts inside a C++ scalar. Price packed ASCII exactly and use the
   [installed JavaScript parser](joint_floor.js) on each possible
   Byte or native segment. Keep only matches to the next JS substring.
4. At a declaration boundary the raw offset, both text offsets and
   marker determine all future choices. Keep the least accumulated
   cost for each state in each width band. Every valid stream gives
   a path of no greater cost. Waiving count limits only lowers this
   bound. Compare the first two bands to 9-L and 26-L separately,
   then test the wide band against each candidate capacity.
5. The [forward checker](parallel_full.py) reconstructs its own wide
   witnesses. Rendering and verifying the actual images proves
   attainability. A [reverse checker](parallel_reverse.py) separately
   scans from the endpoints, keeps all 30 registered assignments at
   their actual prices and reassembles [complete JS bit streams](parallel_reverse.js).
   It even allows reserved native values in its relaxation. It also
   checks the no-ECI exclusion from the first two C++ scalars.

The [reverse replay](out/replay-parallel-reverse.txt) compares all
144 prices across 16 inputs, three classes and three widths. Tests
also compare the earlier and extended word-level bounds independently.
This proves fixed-input minima under the specified contract. The
largest possible reduction over all inputs remains open. The mapping
difference is present in [existing releases](PARALLEL_WORD.md).
Historical priority for these constructions and bounds is unverified.

## Reproduce

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The C++ mapping
check downloads a SHA-256-pinned source archive on its first run.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B -m unittest test_parallel_word
python3 -B parallel_example.py
python3 -B parallel_full.py --base --images out/parallel-full
python3 -B parallel_nine.py
python3 -B parallel_ten.py
python3 -B parallel_reverse.py
python3 -B parallel_word.py out/parallel-ten/fill-input.txt result.png --level L
```

Each family replays five images per input on the required readers.
For additional clean-matrix checks on Linux x86-64 with a JDK, run
`python3 -B reader_prior.py fetch`, then `python3 -B reader_prior.py nine`
and `python3 -B reader_prior.py ten`. See the
[31-L](out/replay-reader-nine.txt) and [30-L](out/replay-reader-ten.txt)
logs. These tests do not measure camera reliability.

Across the 48 additional matrices, six of eight tested reader
versions recovered the text and level. All four C++ versions also
preserved the bytes. Both Java ZXing releases (2.3.0 and 3.5.3)
returned FormatException on every earlier, Byte and optimized
symbol. Use the experiment only with a tested scanner population.
