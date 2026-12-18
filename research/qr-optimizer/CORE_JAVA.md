# A third-reader obstruction for all 940,145 fixed pairs

For the [family with two forced blocks](CORE_FAMILY.md), there is
**no single Model 2 encoding** satisfying the prescribed bytes in
zxing-cpp 2.3.0 and the prescribed text in all three of zxing-cpp,
@zxing/library 0.23.0 and Java ZXing 3.5.3 on the tested OpenJDK 21
runtime. The same conclusion holds with Java ZXing 2.3.0 instead.
This follows from the first nine characters and applies at every
version and correction level under the assumptions of that proof.

The [84-scalar family](CORE_TRIPLE_ALL.md) forces exactly the same
prefix. The proof below also covers its 257,298,363 fixed inputs.

## Proof

The [path coverage check](core_family.py) forces the following words
at the beginning of every successful encoding in the two required
readers. It checks every surviving segment, even if it crosses a
scalar boundary in C++. The [table](core_template.txt) specifies the
first nine positions independently of the later choices.

| Positions | ECI | Mode | Required raw bytes |
|---|---:|---|---|
| 0 | 15 | Hanzi | A1 B1 |
| 1–5 | 30 | Hanzi | A1 C0 A1 C2 A1 DC A1 F1 A1 DF |
| 6–7 | 28 | Hanzi | A1 F4 A1 FC |
| 8 | 20 | Kanji or Byte | 81 61 |

The marker is a whole block. There are four optional cuts within
the second row and one within the third. None of these assignments
has an alias in the joint reader table. Empty declarations emit no
text and the next declaration replaces them. A repeated assignment
between segments leaves their interpretation unchanged. These are
complete double-byte Hanzi units, and FNC1 is outside the contract.

In the [Java 3.5.3 parser](https://repo.maven.apache.org/maven2/com/google/zxing/core/3.5.3/core-3.5.3-sources.jar)
and [2.3.0 parser](https://repo.maven.apache.org/maven2/com/google/zxing/core/2.3.0/core-2.3.0-sources.jar),
`com/google/zxing/qrcode/decoder/DecodedBitStreamParser.java` appends
each segment to the result in order. Hanzi uses GB2312 independently
of ECI. Kanji uses Shift JIS. With explicit ECI 20, Byte also uses
Shift JIS. There is no guessing in these nine characters. Standard
encoding choices do not revise already appended output, and a later
exception cannot recover a successful decode.

The [replay](core_java.py) serializes all 32 partitions, both marker
modes and all three count widths. The [Java helper](CorePrefix.java)
runs the actual parser on each resulting prefix with a terminator.
All 192 per release returned **”±÷≤●∵◆↑‖**. The required ninth
character is **∥** (U+2225), while the returned character is
**‖** (U+2016). The contradiction is independent of all suffix choices.
No claim is made about Java applications with a modified mapping.

## Image controls

The [reader checks](reader_prior.py) include eight images of the
126-byte pair at M and H and four images of the 94-byte witness at
its minimum levels. All 12 gave the required text and level in
@nuintun/qrcode 5.1.0 and zxing-cpp 2.2.0, 3.0.0 and 3.2.2, in
addition to the two pinned readers. The C++ checks include raw bytes.
Both Java releases returned the correct level and the wrong text on
all 12 images. In these samples the only changes were ∥ to ‖.
These are clean grid and PNG tests. The universal prefix argument
above is specific to the 940,145 pairs in the two-block family.

## Replay

Use the complete project and [setup](CORE_ORDER.md#replay) with a
Java runtime capable of running source files. After generating the
examples with `core_floor.py`, `core_bits.py` and `core_family.py`, run

```sh
python3 -B reader_prior.py fetch
python3 -B core_java.py
python3 -B reader_prior.py cores
```

The first command downloads hash-pinned public packages. The other
checks are local. See the [prefix log](out/replay-core-java.txt)
and [image log](out/replay-reader-cores.txt).
