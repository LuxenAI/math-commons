# A direct ending after 48 or 76 opening bits

Use the [forward positive interval](PRESSURE.md) with all 100
non-ASCII opening bits retained (flag 1). Assume there is no ASCII.
Take an unmarked state at 48 bits, or a state on shared Hanzi S
at 76 bits. Limit the remaining base excess d to eight and remaining
Byte words M to 36. **All remaining native cells must be used by
the switch from S to a final singleton page C.**

The [label enumeration](SHORT_LABELS.md) forces a first Byte run,
on 26, 28 or 29. A second group D spends another 24 bits, either
a Byte run or Kanji on 20. We still need S at cost 28 and one exit
at cost 24. The [one-assignment proof](SHIFT_EXIT.md) excludes a
multibyte page after S through 19 d. A singleton terminal cannot
cross since no later singleton could restore alignment. All omitted
words are in the first or last segment, which both use Byte. Thus
every native cell must be retained, even on the first relaxed pass.

## Checking the existing bytes

Apply the [known-prefix parser](QUEUE_WORDS.md) with no native
allowance at the switch to C. D may be any fixed singleton page or
Kanji. For Byte on 20, 26, 28 or 29 require that the entire Byte
excess allowance is spent. On 20 allow halfwidth singletons only,
indexed separately from Kanji. The other three pages cannot continue.
The parser's internal index 25 for halfwidth denotes no new ECI.

* By [ROUND_PRICE](ROUND_PRICE.md), C needs at least three d. It
  needs 15 words through three d with no ASCII, ten through four
  d and nine otherwise. If the dot is still ahead and at most three
  d and one join remain, [NOJOIN38](NOJOIN38.md) requires 37 words.
* For M up to 25 reserve nine ineligible words for C. For larger
  M reserve two, since each C word spends at most two d. Reserve
  one additional ineligible word while the dot is still required.
* On Kanji every remaining D cell adds at most one eligible word
  and uses one native cell. On halfwidth no strict word is eligible.
  Thus both labels obey the same eligibility ceiling as S. Use
  the mixed ceiling while Kanji may emit new low bytes.

No estimate for omitted Byte words is subtracted from the remaining
budget. Larger remaining budgets relax the tests or bypass them.
This keeps cache dominance unchanged.

## Reader controls

Starting with the [374-bit example](BSC_PRICE.md), after nine Byte
words on 29 the pending queue is B7 A1 A7 A6 A7. Rotate those five
bytes by inserting five identical one-byte words on a separate
assignment before S. Both Latin-1 and Shift JIS halfwidth allow
the complete rotation. The text differs between rows, and the
strict and expanded encodings in each row preserve that row's
text, bytes and Q correction level.

| Extra assignment | Strict bits | Expanded bits | Versions |
|---|---:|---:|---|
| 3 | 896 | 438 | 9 → 5 |
| 20 | 920 | 438 | 9 → 5 |

Run `python3 words100.py` after [setup](README.md). The checker
reconstructs the strict spelling, verifies both readers, checks
the [cuts](cuts.py) and [projection](PROJECTION.md), and probes
the guard at each active D or S prefix. Enable `QR_WORDS100`
alongside `QR_QUEUE_WORDS`. The fixtures test the parser and
do not assert a version 10 optimum or historical priority.

For row 820 of the 548-M trial, `100 8 6 34 9 0 5 7 0 1`,
the forward count falls from 63,116,834 to 17,145,530 visits. Both reverse counts are 4,370,730.
The [replay log](out/replay-words100.txt) records the local controls.
Use `python3 expanded_prices.py --case M 548 --tight --rows 820 820`
with the optional guard to reproduce this one row.
