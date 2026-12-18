# Reaching fixed QR inputs with 954 more spellings

The [opt-in encoder](extra_words.py) keeps every earlier fallback and
adds 954 reader-specific spellings for 473 Unicode scalars. For one
[79-scalar input](out/extra-words/input.txt) with 161 prescribed bytes,
the [previous encoder](parallel_word.py) finds no plan. The new one
reaches [12-L](out/extra-words/L.png), [14-M](out/extra-words/M.png),
[17-Q](out/extra-words/Q.png) and [19-H](out/extra-words/H.png).
These are minimum versions under the [fixed reader contract](PROJECTION.md).
This example measures coverage. See the [three joins](CORE_BYTE_JOIN.md)
for actual reductions from existing encodings.

| Added JavaScript word type | Count |
|---|---:|
| Kanji | 89 |
| Byte on ECI 20 | 852 |
| Byte on ECI 28 | 11 |
| Byte on ECI 29 | 2 |

## Why a character on its own can fail

The two readers can put character boundaries in different places.
The JS decoder consumes `EE E3` for 魲 (U+9B72) in Byte mode on ECI 20.
The C++ reader enters with an unfinished `E0` and has already emitted
魲ﾎ ahead of JS. The first new byte completes `E0 EE` for 瑁 and the
second starts another character. The lead remains two. Both readers
finish with the same text. The C++ reader returns the exact prescribed
bytes. Encoding just 魲 with those two bytes fails.

The [table checker](extra_words_check.py) enumerates the native cells
and the Byte discrepancies from the [core word model](CORE.md) using
the installed JS reader and pinned C++ conversion source. It compares
the set difference with [the full table](extra_words.txt). It verifies
the [word list](extra_79.txt), all actual merged segments, and the
state before and after the disagreement. The [reverse parser](parallel_reverse.py)
allows other segmentations without a lead bound. Its prices are
2,510, 2,706 and 2,798 bits for the three width bands. The first
exceeds 9-L, and all four images attain the middle price.

The extra search permits several alternate bytes on the same page.
It checks each spelling at the current raw offset and charges the
actual header, declaration and payload. It also tries the supported
undeclared prefixes. Older pruning rules only apply to the older
searches. Every returned PNG must pass both pinned readers. The
tables make no universal completeness or camera compatibility claim.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). The input format has
text on line one and raw hexadecimal bytes on line two.

```sh
export PYTHONPATH=.deps:.
python3 -B extra_words_check.py
python3 -B -m unittest test_extra_words
python3 -B extra_words.py out/extra-words/input.txt result.png --level L
```

See the [replay log](out/replay-extra-words.txt) and the
[shortest-length proof](CORE_SPINE_TWO.md).
