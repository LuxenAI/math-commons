# A four-character lead inside a complete QR symbol

A 589-character constructed text at level L takes **40-L** in the
expanded reversible optimizer. With the same 1,174 bytes it fits
**30-L**, down from 177² to 137² modules. Both [pinned readers](JOINT_FLOOR.md)
return the text. C++ also returns every byte. The paired plan takes
**13,869 bits**, leaving 11. The previous version has only 13,048.

| Level | Copies | Characters | Bytes | Expanded | Paired | Grid area saved |
|---|---:|---:|---:|---:|---:|---:|
| L | 14 | 589 | 1,174 | [40](out/lead-four/four-14-L-previous.png) | [30](out/lead-four/four-14-L-paired.png) | 40.09% |
| M | 9 | 469 | 934 | [40](out/lead-four/four-9-M-previous.png) | [32](out/lead-four/four-9-M-paired.png) | 32.89% |
| Q | 4 | 349 | 694 | [39](out/lead-four/four-4-Q-previous.png) | [34](out/lead-four/four-4-Q-paired.png) | 21.78% |
| H | 1 | 277 | 550 | [38](out/lead-four/four-1-H-previous.png) | [36](out/lead-four/four-1-H-paired.png) | 9.24% |

Each row is a separate comparison with one fixed input and correction
level. The [two-character family](PULSE_EXIT.md) still has the larger
overall area saving. The advantage here is the recurring price and
a proof that this particular lead can be established and cleared.

## Construction

The [head](lead_four.py) attains the [sharp setup bound](LEAD_SETUP.md)
for ·⊥·⊥. Each following 24-character body contains two copies of
·x for each x in ⊥, ￥, ＄, ←, ∩, ℃ in order. The first 21
characters form one Hanzi segment on 30. The final three use Hanzi,
Byte and Hanzi on 28. C++ emits the same list rotated by four.
The [even-lead rate proof](LAG_EVEN.md) shows this yields the sharp
periodic ratio in that word model. At middle widths one body takes
413 paired bits, while two copies of the shorter two-lead body
would cost 432. The two constructions have different ordering and
raw bytes.

To clear the lead, the tail initially makes both pending dots
produce two C++ characters each. It now has six pending characters.
Use two consecutive conversions in which three native words make
two UTF-8 scalars. Repeat such conversions, changing intervening
characters by native cells or single-character Byte segments, until
the queue is empty. During discovery the search tried alternative
spellings of words that left a pending character unchanged. All
final claims use the single fixed [text, bytes and segmentation](out/lead-four/four-14-L-paired.txt).

## Finite lower bound

Run `PYTHONPATH=.deps:. python3 -B lead_four.py` in the pinned
environment. The [replay](out/replay-lead-four.txt) uses the
[forced-cut proof](TRANSFER_FLOOR.md) on the given data, independent
of the construction. At a cut before a body, record the two readers'
offsets in C++ and JavaScript order. The only reachable rows are

| Offsets | Head | Each non-final body | Final body and tail |
|---|---|---|---|
| (0,0) | 2880, 3072, 3182 | 971, 1037, 1083 | 5349, 5720, 5908 |
| (4,0) | 2326, 2462, 2542 | 399, 413, 419 | 5320, 5672, 5880 |

Each triple gives the minimum unpadded prices at widths 1–9,
10–26 and 27–40. Each non-final body preserves its incoming offsets.
For n ≥ 1 add the head, n−1 intermediate bodies and the final column.
The aligned row gives a lower bound for the expanded optimizer,
which copies one corresponding scalar per word. The second row
is cheaper at every width and gives the joint lower bound.
The longest matched declaration block has 42 bytes.

The checker constructs segment plans at each width through n = 15,
where the expanded price first exceeds even 40-L. For each of
the four selected rows it also checks the [aligned cut bounds](cuts.py),
both optimization results, all smaller version capacities and
the emitted images. For n = 14 a second joint search with no
interior cuts supplied returns exactly 12,833, 13,503 and 13,869
bits. This finite test permits changes of lead and words crossing
segment boundaries under the [joint decoder assumptions](JOINT_FLOOR.md).
Historical priority is unverified.
