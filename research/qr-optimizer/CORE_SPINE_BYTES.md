# Two sharp byte bounds without a text length limit

Use a single [declared clean BMP core](CORE.md) with C++ ahead of JS
by at most two completed scalars. A word is *uncopyable* when the
JS character and bytes have no positive aligned entry in the earlier
`optimize.offers` table. Require one uncopyable pair outside a specified
set. Pairs in that set may still occur, but cannot satisfy the requirement.

| Pairs that do not qualify | Minimum raw bytes | Scalars at equality | Forced pair at equality | Distinct text and raw pairs |
|---|---:|---:|---|---:|
| ∥ with `81 61` | **153** | 79 | 魲 with `EE E3` at position 32 | 1,443,360 |
| Both ∥ with `81 61` and 魲 with `EE E3` | **154** | 84 | € with `A2 E3` at position 34 | 12,459,339 |

Positions start at one. In either equality class there is just one
uncopyable word. At 153 bytes the [known 79-scalar layouts](CORE_SPINE_TWO.md)
supply every minimizer. Only three fixed pairs attain 2,487 bits at
middle widths. At 154 bytes in the second row there are just five
texts. These are byte minima. The second row leaves open shorter
texts using more bytes.

## A smaller grid on the 154-byte inputs

For [one fixed pair](out/core-euro/3176.txt), encoding 帑 directly
into the following Byte segment saves 11 bits, from
[19-Q at 3,187](out/core-euro/3176-kanji.png) to
[18-Q at 3,176](out/core-euro/3176-byte.png). The 93 × 93 grid
becomes 89 × 89, saving **8.42%** before the quiet zone. The two QR
images preserve the same text, raw bytes and Q correction. The
comparison uses the best plan requiring Kanji at that word and the
unrestricted optimum.

All five texts contain ten earlier € words with three one-byte
spellings each. The 11th € uses Hanzi on ECI 28. The [direct
encoder](core_encode.py) covers all 12,459,339 fixed pairs. The
price change removes a version on **1,712,421** pairs. Of those,
295,245 exactly fill 18-Q. The minimum at middle widths is 3,119
bits on 118,098 pairs. The [price table](out/core-euro/prices.csv)
has 53 rows.

## Proof of both byte thresholds

The [weighted search](core_spine_bytes.py) uses the
[ordered reader state](CORE_SPINE_TWO.md) and a flag for a qualifying
transition. If several labels induce the same transition, mark it
whenever any qualifies. This can add paths. The opening and three
closing words contribute eight bytes and four scalars altogether.
All are copyable.

The [byte audit](core_bytes.py) partitions changes by the next
consumed character, or by an empty queue. Each has a determined
one- or two-byte charge. At a complete boundary a copy rotates the
queue. Give it the minimum length in the [copy tables](core_bits.py),
including canonical UTF-8, capped by the change charge for the same
character. Packed ASCII already has a one-byte copy. These positive
charges never exceed the real lengths. Drop singleton copy loops,
which consume bytes without changing the state or setting the flag.

Any candidate of at most 154 bytes has interior charge at most 146.
Take the longest prefix of charge at most 73. It consumes at least
72 unless it is the full interior, so its suffix costs at most 74.
For both exclusion sets, a bucketed shortest path search visits
643,385 forward and 406,958 reverse flagged states at these limits.
At each minimum retain the largest step count among ties. Join
identical reader states if at least one half is marked.

* With only the first exception, two meetings have cost 72 + 73,
  with queue 轸瘢 or 轸鍾. The maximum total length at this price is
  79 scalars including endpoints. The [length proof](CORE_SPINE_TWO.md)
  requires at least 79. Thus equality is completely characterized by
  the 153-byte slice of the [earlier census](CORE_BYTE_JOIN.md).
* With both exceptions the only meetings cost 73 + 73, with queue
  蔆蝗 or 蔆銀. Trace all edges decreasing the flagged distance by
  their full raw length. Any extra charge, deleted loop or nonminimal
  half would exceed the budget at equality. With all compatible labels
  restored there is one prefix per cut and respectively four and one
  suffixes. All paths have length 84. The checker compares every word
  against the [product table](core_template_euro.txt) and verifies the
  sole uncopyable pair on each route.

## Fixed-input optimality and replay

The [fixed-input check](core_euro.py) applies the [whole-block
argument](CORE_FAMILY.md) without imposing the construction's lead or
word boundaries on the competing encodings. Even with a fresh C++
guess at every scalar, the no-ECI paths die at the 14th character.
The first character excludes a Latin-1 prefix. The five graphs cover
123 effective assignment and raw block combinations, 406 JS segment
bitstreams and 860 surviving choices. Every choice factors into the
table and conversely every merged run passes. Distinct raw choices
have equal lengths at each position. Variable positions have fixed
neighbors, so their two adjacent transition costs are independent.

At zero-based position 40, 帑 follows Hanzi and precedes a Byte word
on ECI 20. Using Byte there saves the Kanji header less three payload
bits. A [reverse scan](parallel_reverse.py) checks 18 constrained
prices across three examples and all bands. Six PNGs passed both
pinned readers, including byte recovery in zxing-cpp. Additional
scanner compatibility and historical priority remain open.

With the [pinned setup](CORE_ORDER.md#replay), regenerate the
[weighted](out/replay-core-spine-bytes.txt) and [price](out/replay-core-euro.txt)
logs and the smaller image.

```sh
export PYTHONPATH=.deps:.
python3 -B core_spine_bytes.py
python3 -B core_euro.py
python3 -B -m unittest test_core_euro
python3 -B core_encode.py out/core-euro/3176.txt result.png --level Q
```
