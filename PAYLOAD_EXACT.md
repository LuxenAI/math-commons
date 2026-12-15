# Exact divergent payload prices from 63 through 99 bytes

Fix the [declared paired grammar and two readers](QUEUE_MEET.md).
Require a different end offset for at least one scalar. Use the
[previous notation](PAYLOAD_FLOOR.md). The number R of nonpacked
raw bytes equals 2C + T for C native cells and T Byte-mode bytes.
Packed characters are optional and cannot lower the result.

The exact minimum **payload alone** at every R from 63 to 99 is

    (13R + 3t)/2,

where t is given below. The [37-row table](out/payload-exact/minima.csv)
also lists complete prices and first L fits for the particular
constructions. The complete prices include headers and are not
claimed minimal.

| Nonpacked bytes R | t for odd R | t for even R | Examples in bits |
|---|---:|---:|---|
| 63–76 | 3 | 4 | 63 → 414, 64 → 422, 76 → 500 |
| 77–99 | 1 | 2 | 77 → 502, 78 → 510, 99 → 645 |

For example, the earlier [affine bound with parity](PAYLOAD_FLOOR.md)
only gave 497 at 76 bytes. Here the corresponding 500 bits are
forced and attained. No priority claim is made.

## Exclusion with few Byte words

Let B count Byte-mode JS characters, so T ≥ B. In addition to
C ≥ 30 we have the following disjunction.

* If B = 0, then C ≥ 50.
* If 1 ≤ B ≤ 2, then C ≥ 38.
* Otherwise B ≥ 3.

Take a single divergent excursion. If its peak lead is one,
the [checker](payload_exact.py) retains the Byte-word count up
to two and minimizes C on the complete one-lead transition graph.
The edge weights are zero for Byte and one for native. No packed
nonidentity can arise here. Deleting singleton copies cannot raise
either count. The three layers have 1,628, 5,448 and 8,251 reachable
states. The first cannot reach the end. Each other layer requires
at least 38 native cells.

For lead two or greater, strengthen the second search in the
[payload proof](PAYLOAD_FLOOR.md) to **C + 5B ≥ 50**. Use the same
forward and reverse budgets 17 and 31 with zero header costs.
If the path charge were at most 49, cut immediately *after* the
first step exceeding 17. At most 31 remains. When no internal
step crosses, cut before the terminal triple, whose cost is three.
The search includes every such extra successor, testing the
unfinished prefix and exact ordered queue against the reverse
table. Dominance needs only the location and lead flag since all
assignment and mode changes are free. Cheaper prefixes that
remain within budget are also checked by ordinary intersection.

There are twelve unflagged ordinary contacts, zero flagged
ordinary contacts and zero flagged contacts across one extra step.
This proves the stronger inequality for an excursion reaching
two, implying C ≥ 50, 45 and 40 for B = 0, 1 and 2. The disjunction
combines the two cases and remains valid after restoring any
exterior words.

## From the disjunction to actual symbols

Below 100 bytes B cannot vanish. Below 77 even B ≤ 2 is
impossible, since 38 native cells and one byte already use 77.
Now T has the parity of R. The native and Byte bodies alone cost

    13C + 8T = (13R + 3T)/2.

This increases with T, giving the table. Any packed characters
add at least their [separate body charge](PAYLOAD_FLOOR.md).

Start at the 63-byte or 77-byte construction as appropriate.
Append one aligned ASCII a in Byte mode on 26 when R is even.
Supply the rest as copies of 啊 in Hanzi on 29, each using B0 A1.
These extensions preserve the earlier divergence and realize the
minimum T. The verifier traces the lead and scans all 37 symbols
at L in both readers. See, for example, [76 bytes](out/payload-exact/76-L.png)
and [77 bytes](out/payload-exact/77-L.png). Each symbol has its own
input. No comparison changes text or bytes within a pair.

Run `PYTHONPATH=.deps:. python3 -B payload_exact.py` after
[setup](README.md) and the earlier payload check. The
[replay](out/replay-payload-exact.txt) includes the layer counts,
ordered intersections and measured prices.
