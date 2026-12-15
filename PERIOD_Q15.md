# Sharp prices for 7-Q to 4-Q with at least 15 extra Byte bytes

At t = 15 the least possible expanded price is **374 bits**.
At t = 16 it is **377 bits**. No higher t permits this version
pair. There is no limit on the excess over the periodic minimum
in this result.

Use [the paired Model 2 contract](README.md). Fix Unicode text,
raw payload and level Q within each comparison. Require the least
strict version to be 7 and the least expanded version to be 4.
Choose any minimum-price expanded plan. It must contain an
incompatible Hanzi cell. Indeed the [copyable case](V1.md) has
alternating Shift JIS and Hanzi groups costing at least 20 and
29 bits. Sixteen groups already require 392 bits. With at most
15, copying adds at most 180 to 384, below the version 6-Q
capacity of 608. Count t by summing length minus one for its Byte-mode
scalars. X and Y are the two minimum bit prices before padding.
Both versions use narrow counts.

| Example | Extra bytes | Y−P(t) | Strict | Expanded |
|---|---:|---:|---:|---:|
| Ends BB C2 | 15 | 40 | [613 bits](out/period-q15/15-strict.png) | [374 bits](out/period-q15/15-expanded.png) |
| Ends A0 C2 | 15 | 40 | [613 bits](out/period-q15/15b-strict.png) | [374 bits](out/period-q15/15b-expanded.png) |
| Includes U+2603 | 16 | 35 | [613 bits](out/period-q15/16-strict.png) | [377 bits](out/period-q15/16-expanded.png) |

The two 374-bit examples start with four forced four-byte UTF-8
scalars. Their last expanded run uses assignment 22. Appending
Cyrillic В on that page adds eight bits but requires a new strict
opening. These synthetic examples shrink the grid from 45×45 to
33×33, saving 46.22% of the modules. Priority is unverified.

## Proof

Version 6-Q holds 608 bits. Hence X ≥ 609. Version 4-Q holds
384 bits. At t=16 and Y ≤ 376, the excess over [P](PERIOD.md)
is at most 34, so [the saving bound](PERIOD_35.md) gives X ≤ 588.
For t=17,18,19 at Y ≤ 384 the corresponding upper bounds are
596, 524 and 482. At t=20 already P(t)=390 and P is increasing.

At t=15 suppose Y ≤ 373. Subtract P(15)=334 to leave at most
39 extra bits. Run [the two-sided interval calculation](PERIOD_PHASE.md)
up to score 530+3·39=647. The implicit checks through 731 suffice.
All 126 reverse paths have the same UTF-8 deficit as before. The
14,193 forward paths include 5,262 crossings on 13, 376 on 16
and 114 on 20. The [crossing proof](PERIOD_35.md) still applies.
On 16 or 20 at most 20 bits remain, less than a new assignment
or a Kanji opening plus cell. On 13, after a minimum δ of three,
at most 36 bits remain, one short of even a new declared Kanji
group. A Byte change costs at least 24. Another assignment or
a new native word with its header cannot follow. The same C4
and F0 check excludes catching up on 20.

For the 8,441 aligned paths use the same two boundary charges.
An extra shared group costs at least 41. After Byte on 29 at
δ ≥ 11 there are at most 28 bits left, short of the 29 needed
to start Hanzi. After Hanzi on 29 at δ ≥ 32 no extra cell or
mode fits. Write k and y for the retained count and expanded
price, δ = y−P(k), and v for an extra opening needed to restore
the final page in a strict copy. The maximal possible saving
is 236. Reaching X ≥ 609 through 373 therefore requires Y=373.
Only three classes survive. All end on 22.

| k | δ | v | y | Least remaining Byte body |
|---:|---:|---:|---:|---:|
| 5 | 19 | 1 | 249 | 120 |
| 6 | 27 | 1 | 265 | 104 |
| 6 | 35 | 0 | 273 | 96 |

Since every Byte word covers at most four bytes, j = 15−k extra
bytes require at least ceil(4j/3) exterior bytes. Add v singletons
on 22 to obtain the last column in bits. In every row the total
is 369. Four more bits cannot buy a header or native cell, and
all additional Byte bodies cost multiples of eight. A Numeric
or Alphanumeric segment also needs its own opening. Thus 373
is impossible. The examples attain the next bit price.

After [setup](README.md) run `python3 period_q15.py`. Use
`--rebuild` for the full 647-point traversal. The
[replay](out/replay-period-q15.txt) checks the earlier paths
are unchanged, the price bounds, whole-segment factorizations,
the independent projection and both readers.
