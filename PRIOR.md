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
