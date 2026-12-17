# Equal text forces aligned scalar boundaries without ECI

Take a single Model 2 stream with Numeric, Alphanumeric, Byte, Kanji
and subset-1 Hanzi, without ECI. Use the [pinned reader contract](PROJECTION.md),
with plain text and no FNC1, structured append, malformed data or
normalization. Require both readers to return the same clean text
under `mappings.clean`, excluding U+FFFD. Supplementary UTF-8 scalars
and U+FEFF in the common output are allowed.

**The two readers finish each scalar at the same raw byte offset.**
The result applies even if the Byte segments are interleaved with
arbitrary other modes. On any Byte segment containing a high byte,
the effective JS decoding agrees with the C++ fallback. In particular
no accepted stream in this class loses a leading UTF-8 BOM in JS.

This concerns the two readings of one automatic stream. A competing
stream with explicit declarations may have different scalar boundaries.

## What the readers do

In zxing-cpp 2.3.0 the QR decoder in `qrcode/QRDecoder.cpp` starts a
fresh block for each data segment. `Content.cpp` guesses a single
encoding from all unknown blocks concatenated, then converts them
individually in `Content::render`. Thus a character cannot span two
Byte segments. The C++ fallback is Latin-1, Shift JIS or UTF-8.

In @zxing/library 0.23.0 the JS parser guesses separately on each
Byte segment. `StringUtils.guessEncoding` also returns one of those
three names. Node's `TextDecoder` handles the conversion. A valid
UTF-8 segment containing a non-ASCII scalar passes the UTF-8 test
and takes priority. Every proper continuation byte has its high bit
set and every complete non-ASCII lead increments a multibyte counter.
The test can also admit invalid UTF-8. Invalid JS UTF-8 would produce
U+FFFD, excluded here.

Packed data produce the same ASCII characters. Each native cell
produces one scalar per reader on a clean stream. Both Japanese
decoders consume the legal lead and trail together. Each Hanzi cell
has two bytes at least A1, so a GB18030 four-byte form cannot start.
Unassigned cells that trigger substitution cannot occur. The
[checker](core_auto_align.py) enumerates the actual native ranges.
In particular, the different row thresholds in C++ and JS exclude
all 564 Hanzi cells in rows A5 through AA from the clean JS alphabet.

## Ruling out the three possible shifts

**Latin-1 fallback.** C++ emits one scalar per byte. JS cannot emit
more, so no segment can lose any. Every JS Byte scalar consumes
one byte and the common text forces the same reading at each byte.
Shift JIS singletons outside ASCII give halfwidth kana where C++
would give Latin-1.

**UTF-8 fallback.** Every nonempty C++ Byte block must be valid UTF-8,
since malformed input produces U+FFFD. JS reads every non-ASCII
such block as UTF-8 and all guesses agree on ASCII. For a leading
`EF BB BF` C++ retains U+FEFF while JS drops it. This can only decrease
the JS length, so no such drop occurs.

**Shift JIS fallback.** At the start of a Byte block, `EF` is illegal
as a C++ Shift JIS lead. This excludes any JS BOM drop. Assume a
first unequal token boundary. The next two scalars must agree, so
one token's bytes must be a proper prefix of the other's. There are
7,037 clean C++ Shift JIS tokens. JS Shift JIS consumes each in a
single step and JS Latin-1 agrees with none starting with a high byte.
Comparing with the canonical UTF-8 encoding of the same scalar leaves
exactly one unequal pair.

| Scalar | C++ Shift JIS | JS UTF-8 |
|---|---|---|
| 鬯 | E9 AC | E9 AC AF |

This match leaves a stray `AF` for C++, spelling ｯ (U+FF6F).
It cannot be balanced. Associate every JS ｯ with an occurrence of
C++ ｯ at the final byte of its spelling, even after a possible shift.

* Neither native mode, packed data nor JS Latin-1 emits ｯ.
* JS Shift JIS emits it only from the singleton `AF`. In a Shift JIS
  block the two tokenizations start together and consume identical
  token lengths, so C++ also reads that singleton.
* JS UTF-8 emits it from `EF BD AF`. The first byte cannot begin a
  C++ Shift JIS token. If it is a trail byte, `BD` and `AF` are
  successive C++ singletons. The last byte gives ｯ again.

All associated positions are distinct. The extra `AF` at the end of
the JS 鬯 belongs to none of them. C++ would therefore have strictly
more occurrences of ｯ. Equal text rules out the first unequal boundary.

## Replay

With the [pinned dependencies](CORE_ORDER.md#replay), run from the QR lab root.

    PYTHONPATH=.deps:. python3 -B core_auto_align.py

The [replay log](out/replay-core-auto-align.txt) records the unique
prefix match, BOM controls and alphabet checks. All 7,030 shared
clean Shift JIS tokens have an aligned Byte offer on 20. The
7,117 shared Hanzi and 6,872 shared Kanji cells include exactly twelve
pairs without a positive aligned offer, all Hanzi. They are —,
ⅰ through ⅹ and €.
