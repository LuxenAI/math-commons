# Prior implementations and the exact-payload question

**Existing software already produces some of these symbols.** Segno 1.6.6 automatically reproduced the 68-bit `ｺｲﾝﾛｯｶｰ` example at 1-H. With five supplied modes it also reproduced the 128-bit `東京･大阪` example at 1-M. Both passed the pinned readers. Neither symbol, implicit Shift-JIS, mixed native modes, nor shortest-path segmentation supports a priority claim here.

## What the public source shows

Links identify the exact public registry releases. Paths and line numbers refer to the source archives listed there, relative to each package root.

| Source | Evidence relevant to this comparison |
| --- | --- |
| [PyPI zxing-cpp 2.3.0](https://pypi.org/pypi/zxing-cpp/2.3.0/json), bundled Zint | In `core/src/libzint/qr.c` lines 155–326, the encoder tracks version-dependent Numeric, Alphanumeric, Byte and Kanji costs and credits Project Nayuki. Lines 1475–1496 and 1582–1627 price segments with ECIs and include a Shift-JIS fallback with a noncompliance warning when undeclared. `eci.c` lines 767–814 try single-byte assignments per input segment, falling back to UTF-8. These observations concern bundled source, independent of which writer a wheel enables. |
| [npm qrcode 1.5.4](https://registry.npmjs.org/qrcode/1.5.4) | `lib/core/segments.js` lines 122–222 and 301–313 construct candidate modes and run Dijkstra on runs in a string. Kanji support is optional. `lib/core/byte-data.js` lines 3–9 use UTF-8 for strings and accept explicit bytes. |
| [PyPI Segno 1.6.6](https://pypi.org/pypi/segno/1.6.6/json) | `segno/encoder.py` lines 937–1036 accept text, bytes or supplied segments. Automatic text conversion tries Latin-1, Shift-JIS and UTF-8 in order. Lines 296–313 write optional Byte ECIs and the Hanzi subset indicator. |
| [npm @nuintun/qrcode 5.1.0](https://registry.npmjs.org/@nuintun%2fqrcode/5.1.0) | `esm/encoder/Encoder.js` lines 59–111 consume caller-selected segments, include the Hanzi subset, and choose a fitting version. `esm/encoder/utils/encoder.js` lines 101–118 retain the current assignment and emit an ECI when a Byte charset changes. |
| [PyPI qrcode 8.2](https://pypi.org/pypi/qrcode/8.2/json) | `qrcode/main.py` lines 132–144 and `qrcode/util.py` lines 354–433 use run thresholds, convert text to UTF-8 and preserve byte input. This lab reuses the package's codeword and matrix machinery. |
| [PyPI qrcodegen 1.8.0](https://pypi.org/pypi/qrcodegen/1.8.0/json) | In this Python release, `qrcodegen.py` lines 720–751 select a single Numeric, Alphanumeric or UTF-8 Byte segment for nonempty automatic text. Separate APIs accept ECI and explicit segments. This observation is specific to that port. |

## Reproduce the Segno comparison

From the configured lab, install one extra wheel in the ignored scratch directory. Only the package request uses the network. Keep correction boosting disabled. Each mixed example below has the same 1-M grid, so size alone would hide the different outcomes.

```sh
python3 -m pip install --only-binary=:all: --no-deps --target .tmp/prior/site segno==1.6.6
PYTHONPATH=.deps:.tmp/prior/site python3 - <<'PY'
from io import BytesIO
from PIL import Image
import segno, zxingcpp
from emit import verify

text = '東京･大阪'
raw = bytes.fromhex('938cbea9a5b4f38de3')
parts = [('東', 8), ('京', 13), ('･', 4), ('大', 13), ('阪', 8)]
kana = 'ｺｲﾝﾛｯｶｰ'
for key, data in [('text', text), ('raw', raw), ('mixed', parts), ('kana', kana)]:
    t, r, level = (kana, kana.encode('shift_jis'), 'H') if key == 'kana' else (text, raw, 'M')
    qr = segno.make_qr(data, error=level, boost_error=False, eci=False)
    out = BytesIO()
    qr.save(out, kind='png', scale=6, border=4)
    image = Image.open(BytesIO(out.getvalue())).convert('L')
    read = zxingcpp.read_barcode(image, text_mode=zxingcpp.TextMode.Plain, is_pure=True)
    print(key, qr.designator, read.text == t, read.bytes.hex())
    assert qr.version == 1 and read.ec_level == level
    assert (read.text == t, read.bytes == r) == (key != 'raw', key != 'text')
    if key in ('mixed', 'kana'):
        verify(out.getvalue(), t, r, level, qr.version)
PY
```

For `東京･大阪`, text input returned the intended text and `938c8b9ea591e58de3`. Raw input returned the prescribed bytes and different text. Supplying Kanji, Hanzi, Byte, Hanzi, Kanji preserved both. The unpadded cost is 25 + 29 + 20 + 29 + 25 = 128 bits. See [the fixed-input projection](PROJECTION.md) for how this lab independently rules out a cheaper encoding within its assumptions.

The research question here fixes Unicode, the complete raw byte concatenation and correction level jointly. It asks for both an independent lower bound and a sharp maximum saving over two specified grammars. The [version-one results](V1.md) use the lab's optimized base as comparator. The sampled library paths showed no matching proof. This package comparison cannot establish priority or settle what other implementations, papers or patents contain. Reader acceptance on clean symbols also leaves general scanner interoperability open.

## Two Java optimizers on the 460-bit example

[ZXing core 3.5.3](https://repo.maven.apache.org/maven2/com/google/zxing/core/3.5.3/core-3.5.3-sources.jar)
already optimizes ECI switches. In `qrcode/encoder/MinimalEncoder.java`,
lines 48–54 discuss the benefit of changing assignments, 211–249
add edges, and 413–450 account for declarations, headers and data.
The state tracks the position in the input string, chosen encoder and
mode. The function accepts a string and charset preference. It has
no argument for an independent raw byte sequence.

[Project Nayuki Java 1.8.0](https://repo.maven.apache.org/maven2/io/nayuki/qrcodegen/1.8.0/qrcodegen-1.8.0-sources.jar)
also performs exact mode optimization for its stated model.
`QrSegmentAdvanced.java` lines 63–128 use a four-mode dynamic program
with costs in sixths of a bit. Line 207 uses UTF-8 for Byte. The
sixth-bit unit itself is established practice. The integer weights
in the [crossing proof](SHIFT_PREFIX.md) instead price the mismatch
between the two encoders' pending byte strings.

As a control, give both optimizers the 32 characters in the
[460-bit input](HANZI_SWAP.md), level Q and no other hints except
ZXing compact mode. Disable error-correction boosting in Nayuki.
Both optimizers receive text only. They cannot be scored as solutions
to the prescribed 49-byte task unless those exact bytes match.

| Encoder | Grid | C++ text and Q | JS text and Q | C++ raw payload |
|---|---:|---|---|---|
| ZXing Java compact | 37×37 | Pass | FormatException | 49 bytes, different |
| Nayuki Java advanced | 45×45 | Pass | Pass | 77 bytes, different |
| Paired expanded plan | 37×37 | Pass | Pass | All 49 bytes match |

This directly shows that an existing implementation can reach the
same grid on the text. The difference in the first row begins at
byte 16. The reasons for the JS failure were not isolated. The two
tested entry points do not establish what hand-selected segments
or other versions could do.

Run `python3 compare_java.py` with a JDK supporting source execution
(tested on 21), then `python3 hanzi_swap.py`. The former downloads
two digest-pinned binary jars from Maven Central and invokes them
locally. The [small driver](Compare.java) supplies text over standard
input. The pinned readers inspect PNGs rendered from the returned
grids. The checkpoint includes `out/replay-java-comparison.txt`.
This source comparison supports a narrower description of the result.
It cannot establish first discovery of the lower bound.

## Testing the two shortest isolated cuts

The [isolated-cut lower bounds](CUT_PRICE.md) constrain which
words can remain when a single Hanzi header is removed. The
public APIs sampled above optimize given text. To check whether
they happen to emit either witness anyway, run
`python3 compare_cut.py` with the same Java prerequisites as
`compare_java.py`. Each tool gets the exact text and level Q.
Neither gets the prescribed bytes. All encoding and decoding of
the examples runs locally. The archive contains the
[byte-for-byte log](out/replay-compare-cut.txt).

| Example | Encoder | Grid | Raw bytes | Text in C++ | Text in JS |
|---:|---|---:|---:|---|---|
| 324 | Expanded | 33×33 | 26 | Matches | Matches |
| 324 | ZXing Compact | 29×29 | 30 | Differs | FormatException |
| 324 | Nayuki | 29×29 | 31 | Matches | Matches |
| 348 | Expanded | 33×33 | 29 | Matches | Matches |
| 348 | ZXing Compact | 33×33 | 34 | Differs | FormatException |
| 348 | Nayuki | 33×33 | 39 | Matches | Matches |

Nayuki saves a version on the first text if only reader text
matters. Both of its payloads differ from the specified bytes.
This distinction matters for choosing the objective. These tests
compare two releases on two inputs. They give no evidence about
the date of any mathematical discovery, and the ZXing outcomes
apply only to the tested encoder and reader versions.

## Two text-only encoders on the periodic equality paths

Use `python3 compare_period.py` with the Java prerequisites above.
The lab encoder preserves the full input on the
[double-dot examples](PERIOD_FIT.md). The [projection](PROJECTION.md)
also returns 198 and 454 bits at the narrow counts. For each Java
encoder pass just the text and correction level. All resulting QR
grids were checked locally. See the [hex replay](out/replay-compare-period.txt).

| t, level | Encoder | Width | Payload bytes | C++ text | JS text |
|---|---|---:|---:|---|---|
| 2, Q | Expanded | 29 | 13 | Matches | Matches |
| 2, Q | ZXing Compact | 25 | 10 | Differs | Matches |
| 2, Q | Nayuki optimal | 25 | 19 | Matches | Matches |
| 26, H | Expanded | 41 | 45 | Matches | Matches |
| 26, H | ZXing Compact | — | — | WriterException | No symbol |
| 26, H | Nayuki optimal | 41 | 51 | Matches | Matches |

Both Java optimizers use different bytes whenever they produce
a symbol here. At Q, both meet the smaller version 2 capacity
for their own bytes. These tests concern two specific versions
of the text interfaces. They do not establish priority for the
periodic theorem.

## The four examples one byte above the minimum

The [same Java test](compare_period.py) covers the four
[second-price examples](PERIOD_TIER.md). At H, ZXing compact
produces 29×29 symbols whose JavaScript text matches. The C++
text and bytes both differ. At Q it returns a writer error.
Nayuki produces 29×29 symbols at both levels and both readers
return the intended text. Its H payloads use 21 bytes, its Q
payloads 29. The required lengths are 14 and 22. See the
[measurements](out/replay-compare-period.txt). The comparison
supplies only Unicode and level to the Java programs.

These tests identify prior software capabilities. They cannot
establish the priority of a lower bound. Searches for public
bibliographic records on QR encoding and optimal segmentation
through Semantic Scholar, DBLP and arXiv returned HTTP 403 in
this environment. No negative literature conclusion follows.

## Four constructed payloads at 19 and 27 extra bits

The [Java replay](compare_period.py) also tests the
[19-bit witnesses](PERIOD_NINETEEN.md) at t=8 H and t=5 Q,
then each with a trailing Cyrillic В on page 22. This increases
the expanded price by eight bits. The pinned readers check
every grid locally. The Java encoders receive the text and
correction level alone.

| t | Level | Excess | Required bytes | ZXing compact | Nayuki advanced |
|---:|---|---:|---:|---|---|
| 8 | H | 19 | 23 | Writer error | 31 bytes, 33×33 |
| 8 | H | 27 | 24 | Writer error | 33 bytes, 33×33 |
| 5 | Q | 19 | 19 | 26 bytes, 29×29 | 27 bytes, 29×29 |
| 5 | Q | 27 | 20 | 28 bytes, 29×29 | 29 bytes, 29×29 |

All six returned Java symbols have different payload bytes.
Both readers recover the text in all four Nayuki examples.
The C++ reader recovers the text in both ZXing Q examples,
while the JavaScript reader raises a format exception. See
the [raw-byte comparison](out/replay-compare-period.txt).
Grid size alone cannot resolve the fixed-payload question.
These tests leave priority of the mathematical results open.

## Four inputs within 35 bits of the periodic minimum

Run `python3 compare_period.py` for the pinned public Java writers
and both readers. Their inputs are text and correction level alone.
The [35-bit proof](PERIOD_35.md) fixes raw bytes as well. All
successful Java results in these four cases matched the expanded
grid size and text. None reproduced the required payload.

| t and level | Expanded bits | Width | Required bytes | ZXing Compact bytes | Nayuki optimal bytes |
|---|---:|---:|---:|---:|---:|
| 1 M | 214 | 25 | 15 | 12 | 25 |
| 6 H | 270 | 33 | 22 | WriterException | 31 |
| 16 Q | 377 | 33 | 35 | WriterException | 44 |
| 25 Q | 473 | 37 | 47 | WriterException | 56 |

See the [hex measurements](out/replay-compare-period.txt). These
experiments do not settle priority. A public keyword lookup on
OpenAlex also returned HTTP 403. No conclusion about the absence
of related papers follows from this.

## The two 43-bit excess examples at Q

Run `python3 compare_period.py` to include the [13 and 14
examples](PERIOD_Q14.md). Both public encoders receive the same text
and level Q. The pinned ZXing compact writer reports WriterException
in both cases. Nayuki produces a 33×33 grid for each, with both
readers recovering the text and correction level. Its payloads
use 43 and 46 bytes. The prescribed payloads use 32 and 34 bytes.
The [comparison log](out/replay-q14-java.txt) gives all four byte
strings. This tests the particular entry points used here and
leaves the priority of the 239-bit bound open.

## Ten inputs at the M, Q and L boundaries

Run `python3 compare_steps.py` with the pinned Java libraries
above. Both public entry points receive the Unicode text and
the same correction level. They choose their payload bytes.
No test input leaves the machine. The [log](out/replay-compare-steps.txt)
gives every recovered payload. Widths below exclude the quiet zone.

| Inputs | Count | Fixed-payload width | ZXing compact | Nayuki |
|---|---:|---:|---|---|
| [7-M to 3-M](PERIOD_M.md) | 5 | 29 | 29 | 33 |
| [7-Q to 4-Q, t=11 or 12](PERIOD_Q12.md) | 2 | 33 | WriterException | 33 |
| [8-L to 3-L, 433 bits](PERIOD_L.md) | 1 | 29 | 29 | 33 |
| [8-L to 3-L, 438 bits](PERIOD_L.md) | 1 | 29 | 33 | 33 |
| [Quote move at 3-M](QUOTE_THRESHOLD.md) | 1 | 29 | WriterException | 29 |

Nayuki recovered the intended text through both readers in all ten
cases. ZXing compact produced seven symbols. For the five M symbols,
C++ recovered the intended text and JavaScript raised FormatException.
For the two L symbols, JavaScript recovered the intended text and
the C++ plain text differed. Every emitted control had the intended
correction level in C++. All 17 emitted controls had payload bytes
different from the prescribed bytes.

This compares particular text-only APIs on deliberately selected
inputs. It gives no frequency estimate for other inputs and leaves
priority of the count-dependent inequalities open.

## Public Java encoders on the six-character repetition

Run `python3 compare_orbit.py` with the same Java prerequisites.
The [replay](out/replay-compare-orbit.txt) records widths, text checks
and SHA-256 digests of required and actual payloads. Only the Unicode
text and correction level are supplied to these automatic writers.

| Copies and level | Paired width | ZXing Java 3.5.3 compact | Nayuki Java 1.8.0 advanced |
|---|---:|---:|---:|
| 17 L | 81 | 57 | 57 |
| 34 M | 117 | 77 | 81 |
| 45 L | 117 | 77 | 81 |
| 49 L | 121 | 81 | 81 |
| 106 L | 177 | 113 | 113 |

On these synthetic inputs the text-only encoders give smaller symbols.
Nayuki preserves the text in both readers and returns 24 more bytes
than the specified payload. ZXing compact returns four extra bytes,
the C++ plain text differs and the JS decoder raises FormatException.
Both writers retain the correction level in the C++ reader. All ten
payload hashes differ from the prescribed ones. These controls show
why exact bytes matter to the comparison. They leave historical priority
of the independent-position bound unresolved.

## The two-character lead

Run `python3 compare_orbit.py --pulse` using the same Java setup.
On the [five shrinking inputs](PULSE.md) in table order, the
[controls](out/replay-compare-pulse.txt) give ZXing widths
109, 109, 109, 105 and 105. Each C++ payload has one extra byte,
the C++ text differs and JavaScript raises FormatException.
Nayuki gives 121, 121, 117, 113 and 117. Its text and levels pass
both readers, with respectively 248, 254, 182, 116 and 92 extra
bytes. For example, both Nayuki and the paired encoder use 26-L
for 37 copies. Only the latter preserves the specified raw payload.

At 94 copies, ZXing compact emits a 161-wide symbol with the same
text failure and one extra byte. Nayuki reports 24,181 bits against
23,648 available. The paired plan uses 23,513 bits at 40-L.
These results concern the two selected automatic Java APIs on fixed
synthetic inputs. Both receive only the Unicode string and level.

## Bounds without synchronized positions

The [aggregate proof](AGGREGATE.md) uses counts across the entire
payload. The [setup proof](LEAD_SETUP.md) instead follows both
readers' text and minimizes the cost of reaching a prescribed
difference. The encoder comparisons above establish neither result's
priority. Public metadata requests to arXiv and Semantic Scholar
for QR encoding and segmentation literature returned HTTP 403
at the network tunnel. They supplied no evidence for or against
either result. No private inputs were submitted.

## Savings at fixed excess bytes

A further Crossref title search for public QR segmentation literature
was blocked with HTTP 403. The comparisons above establish no priority
for the bounds in [GAP_SAVINGS.md](GAP_SAVINGS.md) or
[GAP_TWO.md](GAP_TWO.md). These proofs depend on the two named
reader versions, their spelling tables and the specified grammars.

## Decoder history and 60-image test

The decoder behavior underlying these constructions has public
precedents. In [ZXing Java core 2.3.0](https://repo.maven.apache.org/maven2/com/google/zxing/core/2.3.0/core-2.3.0-sources.jar)
(2013), see `qrcode/decoder/DecodedBitStreamParser.java`, lines
89–113 and 135–231. An explicit assignment selects the Byte
character set. Hanzi and Kanji use their own character sets.
In [zxing-cpp 2.1.0](https://pypi.org/project/zxing-cpp/2.1.0/#files),
`core/src/qrcode/QRDecoder.cpp` lines 58–108 and 276–297
request separate mode encodings. But `core/src/Content.cpp`
lines 26–60 clear earlier implicit markers at the first explicit
assignment and ignore later implicit changes. This permits a
single decoding block to cross a mode boundary.

The [reader replay](reader_prior.py) uses both images from each
of 18 [lead comparisons](GAP_MULTI.md), seven
[two-version comparisons](TWO_LENGTHS.md) and five [prefix
comparisons](PREFIXED.md). All 60 symbols gave
the intended Unicode and correction level in ZXing Java 2.3.0
and 3.5.3, @nuintun/qrcode 5.1.0 and zxing-cpp 2.2.0, 3.0.0 and
3.2.2. The three C++ versions also returned the exact raw bytes.
Java and JavaScript receive sampled module grids. The C++ checks
use the PNGs in pure-symbol mode. These are clean decoding tests
and leave camera performance, other readers and mathematical
priority open.

Use CPython 3.12 on x86-64 Linux with Java 17, Node and the
[lab dependencies](README.md). After generating the test images,
run `PYTHONPATH=.deps:. python3 -B reader_prior.py fetch` to
download the six hash-pinned packages. Run the same command
without `fetch` for the [offline replay](out/replay-reader-prior.txt).
No symbol data leaves the machine.
