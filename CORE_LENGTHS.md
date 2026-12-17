# Shorter raw messages can take more QR space

For the [64-scalar cores reaching a lead of two](CORE_RATES.md),
the attainable raw lengths are exactly **122 through 132 bytes**.
The [122-byte witness](out/core-lengths/122-1.txt) takes at least
2,080 bits at middle widths. A [127-byte witness](out/core-lengths/127-1.txt)
attains 1,994 bits. The longer input fits [11-M](out/core-lengths/127-1-M.png)
and the shorter requires [12-M](out/core-lengths/122-1-M.png).

These are minima over a class at each length. The examples differ in
both text and raw bytes. The middle-width plan at 122 bytes has 45
segments and 42 declarations, including the initial assignment.
The plan at 127 bytes needs 43 segments and 36 declarations.
Six fewer declarations account for 72 of the 86 bits saved.

| Bytes | Bits at versions 1–9 | 10–26 | 27–40 | Minimum L | M | Q | H |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 122 | 1,954 | 2,080 | 2,158 | 10 | 12 | 14 | 17 |
| 123 | 1,938 | 2,064 | 2,142 | 10 | 12 | 14 | 17 |
| 124 | 1,908 | 2,018 | 2,096 | 10 | 11 | 14 | 16 |
| 125 | 1,892 | 2,002 | 2,080 | 10 | 11 | 14 | 16 |
| 126 | 1,888 | 1,998 | 2,076 | 10 | 11 | 14 | 16 |
| 127 | 1,884 | 1,994 | 2,072 | 10 | 11 | 14 | 16 |
| 128 | 1,883 | 1,999 | 2,075 | 10 | 11 | 14 | 16 |
| 129 | 1,894 | 2,016 | 2,090 | 10 | 11 | 14 | 16 |
| 130 | 1,914 | 2,036 | 2,110 | 10 | 12 | 14 | 17 |
| 131 | 1,962 | 2,086 | 2,162 | 10 | 12 | 14 | 17 |
| 132 | 1,994 | 2,118 | 2,194 | 10 | 12 | 15 | 17 |

## Proof and replay

Use the declared clean BMP grammar, isolated event and pinned readers
in [CORE_ORDER.md](CORE_ORDER.md). The [bit proof](CORE_RATES.md)
limits all 64-scalar candidates reaching lead two to the same 1,287
ordered bridge paths. Keep the forced head and terminal words. For
each transition restore every permitted spelling, including aligned
copy spellings that rotate a two-scalar queue.

Work from the last word to the first. Store the least suffix cost at
each first assignment, first mode and exact suffix length in bytes.
Prepend a word, add its data and byte count, charge a header if the
assignment or mode differs, and charge 12 bits if the assignment
differs. Start with a sentinel requiring both charges on the last
word. This counts one header per run and one declaration per assignment
run. It allows merging compatible neighbors, which can only lower the
price. The recovered minima all serialize at those prices. No eligible
word here uses Numeric or Alphanumeric mode.

The [checker](core_lengths.py) keeps every length without imposing
a length bound. It tests the exact set of reachable lengths, checks
that the price minima over lengths match the forward proof, and
decodes 66 images. Each row has one middle-width plan rendered at all
four minimum versions. The narrow-width plans exceed 9-L capacity and
are reserialized at 12-L for reader checks. The wide-width plans are
rendered at 27-L. Price minima for separate columns can use different
text or bytes. These results do not establish historical priority.

From the complete project after the [standard setup](CORE_ORDER.md#replay)
run `python3 -B core_gap.py`, `python3 -B core_rates.py`, then
`python3 -B core_lengths.py`. The [output](out/replay-core-lengths.txt)
lists every price and version in the table.
