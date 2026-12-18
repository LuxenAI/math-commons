# Eight versions smaller while preserving every byte

The [broader proof and new 40-L to 30-L examples](PARALLEL_TEN.md)
also confirm 32-L is minimal for the 780-byte example below.

**40-L → 32-L**, from [177 × 177](out/parallel-word/old.png)
to [145 × 145](out/parallel-word/new.png), saves **32.89%** of the
grid area excluding the quiet zone. The input is a synthetic
stress test. Both versions recover the same 642 Unicode scalars
and level L in the two pinned readers. C++ also recovers all 780
prescribed bytes. This reduction is relative to the previous
[fixed-payload optimizer](prefixed.py).

| Fixed input | Earlier minimum | New minimum | Old → new data segments |
|---|---:|---:|---:|
| [642 scalars, 780 bytes](out/parallel-word/input.txt) | 22,512 bits | 15,258 bits | 513 → 292 |
| [645 scalars, 783 bytes](out/parallel-word/repeat/input.txt) | 22,568 bits | 15,346 bits | 514 → 294 |

Each row compares exactly the same text and bytes. Each saves
eight versions. These are proved minima in the two specified search
models for these inputs. The maximum possible saving over all
inputs remains open.

## Compatibility

This is an opt-in experiment for zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0 in Node 24.22.3. It relies on a difference
in the readers' charset handling. Use the [ordinary text encoder](TEXT_QR.md)
when the scanner population is unknown.

On the first pair, six of eight tested reader versions recovered
both texts and levels. C++ 2.2.0, 2.3.0, 3.0.0 and 3.2.2 also
returned the full payload. ZXing JS and @nuintun/qrcode 5.1.0
passed. ZXing Java 2.3.0 and 3.5.3 returned FormatException on
**both** symbols. See the [control log](out/replay-reader-parallel.txt).
These tests use clean images and sampled matrices. Camera performance
and standards interoperability are untested.

## How one new word helps

The [extension](parallel_word.py) makes one change to the allowed
JavaScript spellings in the [paired search](paired.py). It permits
Kanji bytes 81 61 for ∥ (parallel to, U+2225). Those bytes under
ECI 20 give ‖ (double vertical line, U+2016) in C++. These two
characters are distinct. Substituting one for the other in isolation
would fail verification. The encoder never changes the requested text.

In a working plan C++ is one character ahead at this point. An
excerpt of the [new segments](out/parallel-word/new.txt) shows why
both readers get the right characters in order.

| ECI | Mode | Hex | JS | C++ |
|---:|---|---|---|---|
| 28 | Hanzi | A1 F4 | ◆ | ↑ |
| 28 | Hanzi | A1 FC | ↑ | ∥ |
| 20 | Kanji | 81 61 | ∥ | ‖ |
| 28 | Hanzi | A1 AC | ‖ | ′ |
| 28 | Hanzi | A1 E4 | ′ | ∩ |

C++ had emitted ◆ just before these rows. Both readers finish
the complete 49-character middle part at the same position. The
earlier optimizer can encode that text at a different raw offset.
For the shorter example the earlier plan reads a 93-byte middle
part and the new plan reads a 94-byte middle part. The raw stream
contains both parts in sequence. The two surrounding strings have
alternate spellings that absorb the other part, preserving the
entire raw stream. Many more adjacent words can then use the same
assignment and share one header. This accounts for the large
saving from such a small change in the allowed spellings.

To construct the examples we searched the one-character lead graph
for a path through 81 61. Then we grew the two surrounding strings
by replacing one byte with another spelling of the same scalar.
Several rounds of replacement produce a queue of bytes matching a
middle part. We searched over possible spellings of the earlier
middle part and favored adjacent words with common assignments.
Those search heuristics found the examples. Reproduction needs
only the [saved pieces](parallel_case.json) and [assembly](parallel_example.py).

## Independent lower bound

The [price checker](parallel_bound.py) keeps completed C++ scalars
and unfinished raw bytes. The encoder instead precomputes the end
of a C++ word when it consumes its first byte. The checker also
uses fractional costs and tries all declarations without the
encoder's assignment or length shortcuts. Both use the pinned
C++ scalar table. The comparison extends the previous grammar
only for the one native spelling on declared paths.

1. The first letter ط excludes an ASCII or implicit Latin-1
   prefix. Test each no-ECI root independently by advancing every
   matching raw offset, even ignoring guess failures. None reaches
   the prescribed endpoint.
2. At each JS character boundary keep its raw offset, start of
   pending bytes, number of complete C++ scalars, assignment and
   last mode. Try all declared pages if no C++ word is pending.
   Otherwise the page must stay fixed. Append each matching JS
   word. Decode only the available raw prefix using the pinned
   stateless, prefix-free scalar conversions. Reject a completed
   mismatch. Carry at most three unfinished bytes. Even impossible
   pending prefixes cannot lower a terminal price as the final
   state must consume all bytes and all characters.
3. Measure open segments in sixths of a bit. Add 20 per digit,
   33 per packed alphanumeric, 48 per Byte byte or 78 per native
   cell. Round upwards only when closing, including at the end.
   At an identical state, all continuations are monotone in that
   cost, so only the least survives. Merging adjacent declared
   segments of the same mode and assignment cannot hurt. As in
   the earlier search, no count overflow can fit its width band.

The [two programs agree](out/replay-parallel-word.txt) on all
12 prices across two inputs, two models and three header widths.
For the first input the wide-width results exclude 39-L at 22,496
bits and 31-L at 14,744 bits respectively. Every narrower band is
excluded separately. The actual images establish attainability.

## A sharp 520-bit bound for the inserted string

For this part freeze the surrounding spellings from the first row.
The old and new prices before insertion are 20,360 and 14,738 bits.
The earlier path starts by consuming D8 B7 under 26 and stays on
26. The new one consumes D8 under 24 and then B7 under 20.

Insert a string of high, single-byte words at these different
positions. The new stream starts its insert with B7. Each new word
uses the preceding old byte and the last old byte must be B7, so
the two concatenations match. The earlier price must increase by
at least 2,137 bits to exclude 39-L. Each scalar can add at most
40 bits and the final switch back at most 32. Thus at least
53 scalars are necessary.

The [independent check](parallel_connector.py) tracks the pending
byte, set of cheapest earlier assignments, chosen new assignment
and new price. For the earlier spelling only the cheapest pages
matter. When a next page is shared, intersect the sets and pay
eight bits. Otherwise all allowed next pages tie after paying 40.
Any more expensive page costs at least 32 extra bits and can
save at most that on a subsequent change. At identical states
keep the greatest earlier minimum to test the threshold. Final
merging can save at most 32 new bits, so 552 before merging
suffices for a search through 520.

Across 187,540 states, below 520 added bits on the new path the
earlier path can increase by at most 2,112. The 53-scalar insert
attains 520 and adds 2,152 on the earlier path. Both minima are
sharp for this restricted insertion problem. The full-input proof
above permits arbitrary paths again.

## Replay

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The first
paired search downloads the SHA-256 pinned zxing-cpp source from
PyPI to build its character table. Run from the project directory.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B parallel_example.py
python3 -B parallel_word.py out/parallel-word/input.txt result.png --level L
python3 -B parallel_bound.py out/parallel-word/input.txt
python3 -B parallel_connector.py
python3 -B -m unittest test_parallel_word
```

For the six extra reader checks on Linux x86-64 with a JDK, run
`python3 -B reader_prior.py fetch` then `python3 -B reader_prior.py parallel`.

## Prior work and limits of novelty

The character mapping difference is reproducible in existing
software. [Nayuki Java 1.8.0](https://repo.maven.apache.org/maven2/io/nayuki/qrcodegen/1.8.0/qrcodegen-1.8.0.jar)
accepts U+2016 as Kanji and rejects U+2225. [Segno 1.6.6](https://pypi.org/project/segno/1.6.6/)
with Shift JIS produces identical matrices for U+2016 and raw
81 61. Reading that single cell reproduces the two different
characters. See the [reference log](out/replay-parallel-reference.txt).
With Segno installed, run `python3 parallel_reference.py /path/to/qrcodegen-1.8.0.jar`.

The offset construction, restricted insert bound and fixed-input
prices were derived in this lab. The reference tests establish
behavior in those releases. Historical priority remains unverified.
