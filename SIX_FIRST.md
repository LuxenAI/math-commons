# Exactly six inputs attain the first saving

In the [declared paired grammar](paired.py), **one text and byte pair**
attains the least price of a divergent encoding. **Exactly six pairs**
attain the least price that strictly improves on the expanded optimizer.
Both sets are the same at all three widths. An input here is the pair
of prescribed Unicode text and raw bytes. Choices of mask, correction
level, padding and image scale are not counted. Use the [two pinned
readers](QUEUE_MEET.md). Historical priority is unverified.

## Building the six pairs

Start with the sole [minimum divergence](boundary_example.py), which
has 33 characters and 63 bytes. In the order below insert a second
copy of the indicated scalar immediately before its original. The
indices start at zero and include earlier insertions. Each inserted
word returns the same scalar in both readers.

| Index | Scalar | Raw hex | Assignment | Mode |
|---:|---|---|---:|---|
| 1 | ± | B1 | 15 | Byte |
| 5 | ● | A1B4 | 28 | Byte |
| 7 | ♂ | 8189 | 20 | Kanji |
| 16 | 坤 | A95B | 28 | Byte |
| 18 | 壑 | C0A4 | 28 | Byte |
| 20 | 陪 | 9486 | 20 | Kanji |
| 24 | 醵 | F4E4 | 28 | Byte |
| 28 | 跟 | E6EE | 20 | Kanji |
| 30 | 躲 | B8FA | 28 | Byte |
| 37 | 漯 | BAAA | 28 | Byte |

From this 43-character template, delete any one inserted Byte word
on assignment 28. All six results have 42 scalars and 80 bytes.
The assignment column for each insertion describes its label in
the paired template.

| Omitted scalar at index | Narrow expanded bits | Narrow paired bits | Bits saved at narrow, middle, wide |
|---|---:|---:|---|
| [● at 5](out/six-first/5/42-L-paired.png) | 1348 | 1329 | 19, 20, 8 |
| [坤 at 16](out/six-first/16/42-L-paired.png) | 1349 | 1329 | 20, 20, 8 |
| [壑 at 18](out/six-first/18/42-L-paired.png) | 1349 | 1329 | 20, 20, 8 |
| [醵 at 24](out/six-first/24/42-L-paired.png) | 1349 | 1329 | 20, 20, 8 |
| [躲 at 30](out/six-first/30/42-L-paired.png) | 1349 | 1329 | 20, 20, 8 |
| [漯 at 37](out/six-first/37/42-L-paired.png) | 1347 | 1329 | 18, 20, 8 |

All six use 1,477 → 1,457 bits at middle widths and 1,521 → 1,513
at wide widths. These savings concern bit prices. The [shortest
version improvement](SHORTEST.md) takes one more character.

## Exhaustion

The [weighted search](FIRST_VERSION.md) excludes any path with
completed lead at least two through 1,456 narrow or 1,558 middle
bits. It covers the three thresholds T = 1,329, 1,457 and 1,513,
since any wide plan at the last price can only become cheaper at
middle widths. Count fields cannot overflow at these prices.

As in [the first savings proof](EARLIEST.md), at most one interval
can diverge. A divergent interval costs at least 1,094, 1,168 or
1,218 respectively. At these minima there is no room for exterior
words. At T there can be no exterior words either if the plan wins.
To check this, write Y for the interval price and C for the aligned
copy that preserves its JS word boundaries. With any exterior word,
Y ≤ T − 18. With both declarations lost in the replacement there
must be a dependent segment on each side, since packed modes need
no specific assignment. These cost at least 20 bits each even
without declarations. Hence Y ≤ T − 40 in that case.

| Upper bound on C − Y | Narrow | Middle | Wide |
|---|---:|---:|---:|
| Y ≤ T − 18 | −18 | −22 | −36 |
| Y ≤ T − 40 | −56 | −64 | −80 |

These bounds cover the possible extra 12 or 24 bits. Thus every
winner at T consists of one complete divergent interval, with C
strictly greater than Y.

Run `PYTHONPATH=.deps:. python3 -B six_first.py` after the earlier
bounds. The [enumerator](six_first.py) keeps the paired state, a
normalized row of aligned prices and the remaining budget. At
each edge the increase in C less the increase in Y is added to
the maximum further gap. Only prune when even this maximum cannot
qualify. Keep every distinct history, including all ties, when
recovering paths. At the divergence minimum allow any gap. At T
require a gain of at least one. Each width yields exactly the
seed and the six listed traces. Direct comparison verifies the
full word sequences, bytes and labels.

The copy price C can exceed the true expanded optimum because
the expanded plan can move word boundaries. The [replay](out/replay-six-first.txt)
therefore verifies every pair separately with the independent
aligned and whole-input checks from [the onset proof](EARLIEST.md).
All 36 rendered symbols pass both readers, including a fixed
version 27-H test of the wide price.
