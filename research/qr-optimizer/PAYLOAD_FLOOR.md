# The least payload and the best line through it

Consider a [declared paired plan](paired.py) with at least one
different scalar boundary under the [two pinned readers](QUEUE_MEET.md).
Let C count Kanji and Hanzi cells together, B count JS scalars in
Byte mode, T count bytes in Byte mode, and P count Numeric and
Alphanumeric characters. Each packed character supplies one byte.
Write R = 2C + T for the nonpacked byte count and D for all payload
bits before declarations, segment headers, terminator and padding.

Then **R ≥ 63** and

    D ≥ 414 + (44/7)(R − 63) + ceil(10P/3).

The slope 44/7 is the largest possible at this intercept. The
proof allows arbitrarily many pending characters and all five
data modes. The theorem concerns divergent encodings. An aligned
plan can be cheaper on the very same input. This derivation makes
no claim of historical priority.

| Input and segment trace | C | B = T | R | D | Overhead at narrow widths | Scanned versions L / M / Q / H |
|---|---:|---:|---:|---:|---:|---|
| [33 scalars](out/payload/63.txt) | 30 | 3 | 63 | 414 | 680 | [7](out/payload/63-L.png) / [8](out/payload/63-M.png) / [10](out/payload/63-Q.png) / [12](out/payload/63-H.png) |
| [39 scalars](out/payload/77.txt) | 38 | 1 | 77 | 502 | 780 | [8](out/payload/77-L.png) / [9](out/payload/77-M.png) / [11](out/payload/77-Q.png) / [13](out/payload/77-H.png) |

The second point has 14 more bytes and 88 more bits of payload.
Both have P = 0. The replay checks the actual segment prices in
each band and reads each rendered image in both readers with fixed
text, correction level and prescribed C++ bytes. The inputs differ
between rows.

## Three sharp resource bounds

    C ≥ 30,    C + 4B ≥ 42,    C + 5B ≥ 43.

Choose one excursion as in the [queue proof](QUEUE_MEET.md). All
counts outside it are nonnegative. The first Hanzi and the last
three native cells contribute four units to each count. Charge one
unit per native cell in the rest, zero per packed character and w
per Byte scalar. Ignore all opening costs.

If the completed lead never exceeds one, use the
[one-character transitions](earliest_dp.py). A singleton copy
can be deleted without changing the prefix or queue. The remaining
graph includes zero completed lead with an unfinished prefix.
Dijkstra's algorithm with nonnegative weights gives 30, 42 and 43
for w = 0, 4 and 5, including the endpoints. Extract the minimizing
paths for the latter two runs to get the table above.

Otherwise use the [bidirectional search](MULTI_LEAD.md). Its
1,203,932 audited transitions include all native identities. In a
synthetic copy charge zero if a packed spelling is possible and
w otherwise. This can only undercharge. Preserve the lead flag
under dominance. At each distance, close zero-weight transitions
until no more states appear. A prefix includes its assignment.
The charge therefore needs no assignment or mode information at
a cut.

| w | Forward budget | Reverse budget | Forward keys | Reverse keys | Flagged meetings | Lower bound |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 11 | 18 | 692,952 | 68,173 | 0 | 30 |
| 5 | 17 | 31 | 754,077 | 13,628,028 | 0 | 45 |

For budgets f and r, every total at most f + r + 1 − max(1,w)
has a cut within both budgets. Indeed, immediately before the
first word exceeding the forward budget, the prefix charge is at
least f + 1 − max(1,w). The remaining charge fits the reverse
budget. The initial and terminal seeds each fit their own budget.
If the crossing would lie in the terminal triple, cut before that
triple. At least one side records the required lead. No such cut
was found. Interpolate the two bounds with weights 1/5 and 4/5 to
obtain C + 4B ≥ 42. The first scanned row attains 30 and 42.
The second attains 43 for the unrestricted C + 5B bound.

## Convert to bits

Since T ≥ B, we have 4R = 7C + (C + 4T) ≥ 252 and

    7(13C + 8T) − 44R = 3(C + 4T) ≥ 126.

Packed characters cost at least 10/3 bits each in aggregate, with
the final sum rounded up. For a stronger integer test use the
smallest T with the parity of R satisfying

    T ≥ max(0, ceil((84 − R)/7), ceil((86 − R)/9)).

These two fractions follow by substituting C = (R − T)/2.
The nonpacked cost (13R + 3T)/2 increases with T. Add at least
[680, 754 or 804 bits](OPENING_FLOOR.md) by count width to
bound the complete pre-terminator price. These independent minima
are simultaneously attainable at 63 bytes.

## Replay

After the [setup](README.md) run
`PYTHONPATH=.deps:. python3 -B payload_floor.py`. The
[checker](payload_floor.py) regenerates the transitions, compiles
the search, tests the integer formula by enumeration for 63 through
255 bytes and compares it with the [larger examples](TUNED.md).
For example the 1,020-byte L plan spends 6,672 payload bits against
a floor of 6,630. See the [transcript](out/replay-payload-floor.txt).
