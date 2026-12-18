# Three Byte joins save 33 bits on 18,558,309 fixed pairs

The [shortest cores with a different uncopyable word](CORE_SPINE_TWO.md)
give 1,860 distinct 79-scalar texts. For every text and every admitted
raw spelling, three Kanji segments can be absorbed into their following
Byte segments. The [direct encoder](core_encode.py) reaches the
optimal price for all **18,558,309** pairs under the
[two-reader contract](PROJECTION.md).

Compare the best plan that uses Kanji at those three positions with
the best unrestricted plan. The savings remove a QR version at one or
more correction levels on **8,125,386 pairs (43.78%)**. Of these,
2,980,540 improve at both L and Q. Every comparison keeps the text,
raw bytes and correction level fixed. The examples are synthetic.

| Fixed input | Three Kanji segments | Three joins | Pairs dropping one version | Exact fills |
|---|---|---|---:|---:|
| [153 bytes](out/core-byte-join/11-L.txt) | [12-L, 2,625](out/core-byte-join/11-L-0.png) | [11-L, 2,592](out/core-byte-join/11-L-3.png) | 3,398,179 | 171,888 |
| [157 bytes](out/core-byte-join/13-M.txt) | [14-M, 2,705](out/core-byte-join/13-M-0.png) | [13-M, 2,672](out/core-byte-join/13-M-3.png) | 3,088,870 | 57,613 |
| [153 bytes](out/core-byte-join/16-Q.txt) | [17-Q, 2,633](out/core-byte-join/16-Q-0.png) | [16-Q, 2,600](out/core-byte-join/16-Q-3.png) | 4,609,044 | 217,320 |
| [153 bytes](out/core-byte-join/18-H.txt) | [19-H, 2,537](out/core-byte-join/18-H-0.png) | [18-H, 2,504](out/core-byte-join/18-H-3.png) | 1,025 | 115 |
| [161 bytes](out/core-byte-join/19-H.txt) | [20-H, 2,751](out/core-byte-join/19-H-0.png) | [19-H, 2,718](out/core-byte-join/19-H-3.png) | 8,808 | 0 |

## The local price difference

At zero-based positions 16, 45 and 57 the JS characters are 俶, 喧
and 脂. Each is a two-byte word in ECI 20. It follows a Hanzi word
and precedes a one-byte Byte word on the same assignment. Using Byte
for the middle word costs three more payload bits, but removes a
Kanji header. The net saving per position is 9, 11 or 13 bits at
widths 1–9, 10–26 or 27–40. The three neighborhoods are disjoint.
Their costs add even when other parts of the optimal plan vary by
width. All actual minimum versions fall in the middle band.

## Why no cheaper parsing was missed

The [length proof](core_spine_two.py) reconstructs the
[compact table](core_template79.txt) from all shortest queue paths.
The [fixed-input checker](core_byte_join.py) then allows competing
encodings without the lead, length-of-run or word-boundary rules
of that construction. The first character excludes a Latin-1 prefix.
Without ECI, even granting the C++ decoder a fresh choice of 3, 20,
26, 29 or 32 per scalar, all raw paths fail at the 32nd character.

Apply the [whole-block argument](CORE_FAMILY.md) to every text.
The C++ graph includes all 196 effective assignment and raw block
combinations up to 12 bytes. The JS parser checks 806 distinct
segment bitstreams. All 481,024 surviving choices across the 1,860
graphs factor into table words, including the mandatory 魲 spelling.
Conversely, every combination passes the merged-segment checks.

Distinct raw alternatives are prefix free within each position. Every
variable label has fixed neighbors. Group choices by raw word, then
minimize the two affected transitions for each width separately. The
[histogram](out/core-byte-join/prices.csv) combines independent choices
by addition of lengths and costs and multiplication of counts.
Each text contributes exactly the product of its raw choice counts.
All 951 buckets are tested against the QR capacities. Counting
pair and level together gives 3,208,236 reductions after one join,
6,831,360 after two and 11,105,926 after three.

For each row in the table the checker renders all four join counts.
The [reverse parser](parallel_reverse.py) independently prices all
eight Kanji masks for each example in each band, 120 checks in total.
Every PNG is verified by zxing-cpp 2.3.0 Plain with exact bytes and
@zxing/library 0.23.0 under Node 24.22.3. Compatibility beyond those
readers is unproven.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). The first two commands
regenerate the graph and [log](out/replay-core-byte-join.txt).

```sh
export PYTHONPATH=.deps:.
python3 -B core_spine_two.py
python3 -B core_byte_join.py
python3 -B -m unittest test_core_byte_join
python3 -B core_encode.py out/core-byte-join/11-L.txt result.png --level L
```
