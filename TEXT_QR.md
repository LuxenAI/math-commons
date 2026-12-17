# Smaller QRs for the same Unicode text

Use [text_qr.py](text_qr.py) when the receiver needs the same text
and correction level and **may receive different raw bytes**.
For a byte-for-byte protocol, use [prefixed.py](PREFIXED.md).
Both commands render and verify the final image with the two
[pinned readers](README.md).

```sh
export PYTHONPATH=.deps:.
python3 -B text_qr.py 'https://example.com/café/東京駅' url.png --level L --declared
python3 -B text_qr.py '新宿駅南口集合' station.png --level Q
```

In Python, `text_qr.first(text, level, declared=True)` returns
`version`, `plan`, `raw` and `png`. The default can let readers infer
a Byte encoding. **Use --declared for broader reader support.**
It requires an explicit character-set assignment for Byte data
outside Latin-1. Native Kanji and Hanzi remain available without
a declaration. Test on the intended devices before printing.

For a [replayable size certificate](TEXT_PROOF.md) append
`--proof output.json`. The proof file contains the original text.

## Examples

In each row the first version is the smallest found by the
[fixed-byte encoder](prefixed.py) with canonical UTF-8 bytes.
The other two use the exact same Unicode, with no URL rewriting
or normalization. These example.org and example.com addresses are
encoding tests.

| Input | Level | UTF-8 | Shortest | Declared | Grid area saved |
|---|---|---:|---:|---:|---:|
| https://example.com/café/東京駅 | L | [3](out/text-qr/url-utf8.png) | [2](out/text-qr/url.png) | [2](out/declared-text/url.png) | 25.68% |
| 新宿駅南口集合 | Q | [3](out/text-qr/station-utf8.png) | [1](out/text-qr/station.png) | [1](out/declared-text/station.png) | 47.56% |
| สวัสดีครับ | Q | [3](out/text-qr/hello-utf8.png) | [1](out/text-qr/hello.png) | [1](out/declared-text/hello.png) | 47.56% |
| 東京都千代田区丸の内1-9-1 | H | [5](out/text-qr/address-utf8.png) | [3](out/text-qr/address.png) | [3](out/declared-text/address.png) | 38.57% |
| https://example.org/北京市/故宫博物院 | M | [4](out/text-qr/museum-utf8.png) | [3](out/text-qr/museum.png) | [3](out/declared-text/museum.png) | 22.77% |

The previous five [prefix inputs](PREFIXED.md) had prescribed mixed
payloads. Releasing that constraint gives the following comparison.
For the last input the payload grows from 293 to 303 bytes, while
the price falls from 4,762 to 2,236 bits. Long runs now share a
single native-mode header.

| Level | Fixed → free version | Free bits | Declared bits | Area saved |
|---|---|---:|---:|---:|
| L | 8 → [6](out/text-qr/8-L.png) | 911 | 923 | 29.99% |
| M | 9 → [6](out/text-qr/9-M.png) | 829 | 854 | 40.16% |
| Q | 12 → [8](out/text-qr/12-Q.png) | 834 | 859 | 43.17% |
| H | 14 → [10](out/text-qr/14-H.png) | 861 | 883 | 39.03% |
| H | [26](out/prefixed/26-H-prefixed.png) → [17](out/declared-text/26-H.png) | 2,236 | 2,244 | 50.65% |

## How the encoder and checkers differ

The encoder runs a shortest-path search over Unicode positions,
mode, packing phase and current character set. For each scalar it
enumerates the reversible Byte, packed and native spellings. The
data links store the chosen bytes. Three no-declaration searches
assume a common implicit Byte encoding of Latin-1, Shift JIS or
UTF-8. A fourth permits explicit changes after an optional Latin-1
prefix. The declared option uses only the Latin-1 and fourth routes.

Each route first ignores reader guesses. If the minimum fails its
guess, a [second pass](GUESS_STATE.md) keeps parser states for the open
Byte run and the aggregate of all Byte data. It allows splits
between adjacent Byte runs without storing every possible history. Try the
resulting candidates in ascending price order. The two pinned
readers must recover the text and correction level. C++ must also
recover the encoder's chosen bytes.

This encoder searches matched character boundaries. To check the
ten results, [a separate program](free_floor.py) enumerates entire
segments backwards from every endpoint, relaxing guess checks and
overflow. For plans with differing reader boundaries add the
cheapest JavaScript payload for each character and the cost of
[14 mandatory declarations and data starts](QUEUE_FLOOR.md).
The lower of these bounds matches the default encoder at each of
the three count widths on all ten inputs. This certifies those
minima even allowing the earlier paired grammar. It leaves open
whether an arbitrary input benefits from differing boundaries.

## Compatibility and the largest saving

The [length proof](UTF8_FLOOR.md) gives the sharp global reduction of
**68.562264%**. With a declared spelling the same fraction is attained
by 380 halfwidth Katakana KA characters. The [173 × 173 UTF-8 grid](out/declared-text/H-max-utf8.png)
shrinks to [97 × 97](out/declared-text/H-max-short.png) at level H.
Both images carry explicit declarations. Repeating one character
is a test of the limit. This fraction does not predict typical
savings.

For the declared route alone, at UTF-8 length U the exact price
floor across all texts becomes

    min( D + ceil(10U/3), B + 8 ceil(U/2), B + 12 + 8 ceil(U/3) ).

Here D and B are the Numeric and Byte headers. The no-Byte bound
is unchanged. Without declarations, any Byte words have Latin-1
and cost at least four bits per UTF-8 byte. Mixing other modes
costs at least the Numeric price overall. With a declaration and
one Byte segment pay the third bound. Any additional segment's
header covers rounding 8U/3 up to 8 ceil(U/3). A single Byte
segment with assignment 9 can use one byte for each € (three
UTF-8 bytes), α (two) or a (one), attaining the third price.
Thus the longest possible text by UTF-8 length is now 3(m−1)
and there is no missing length. Here m is the ordinary Byte limit.

| Level | Original UTF-8 baseline → declared | Requiring declarations on both sides |
|---|---|---|
| L | 38 → 20 | 38 → 20 |
| M | 38 → 20 | 38 → 20 |
| Q | 26 → 13 | [12](out/declared-text/Q-both-utf8.png) → [5](out/declared-text/Q-both-short.png) |
| H | 39 → 20 | 39 → 20 |

These are area maximizers. For the second column, bound the old
version by one UTF-8 segment, as in the length proof. For the last
column allow one fewer byte at each old capacity to pay for ECI 26.
The [checker](declared_text.py) evaluates both. At Q exactly 177
UTF-8 bytes fit 11-Q unmarked, while a declaration needs version 12.

Two Java versions and three additional C++ versions passed all
17 default images. @nuintun/qrcode 5.1.0 recovered four of 17.
It misread unmarked Byte data in the others. With the declared
setting all six additional decoders and both pinned readers
passed the 17 re-encodings, ten images from five maximum-saving
pairs and the [two Thai notice images](RECORD_COUNTS.md). The comparison uses clean images and sampled matrices.
Arbitrary readers and camera conditions remain untested.

## Replay

Use the [project setup](README.md) and run the following commands.

```sh
export PYTHONPATH=.deps:.
python3 -B check_prefixed.py
python3 -B free_floor.py
python3 -B check_text_qr.py
python3 -B utf8_floor.py --boundaries
python3 -B declared_text.py
python3 -B record_counts.py
python3 -B record_independent.py out/record-counts/independent.csv
python3 -B record_examples.py
python3 -B reader_prior.py fetch
python3 -B reader_prior.py text
python3 -B reader_prior.py declared
```

See the [text checks](out/replay-text-qr.txt), [declared checks](out/replay-declared-text.txt),
[default readers](out/replay-reader-text.txt) and
[declared readers](out/replay-reader-declared.txt).
