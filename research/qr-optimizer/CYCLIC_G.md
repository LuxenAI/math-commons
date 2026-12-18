# A four-unit bound before a final single-byte page

Use a [positive interval](NARROW_L.md) in the forward direction.
First use one or more two-byte words on ECI 29, freely mixing
ordinary Hanzi and Byte. Then use shared Hanzi S on 30 including
the exceptional middle dot. End with fewer than 87 non-ASCII
words on one declared single-byte page C. The interval goes from
an alignment or crossing to the next alignment or crossing.
The text, raw bytes and correction level are fixed between encoders.

Count base word length minus one, discounting one for each eligible
native pair, as d. Let u count greedy joins among the base masks
of the words on 29 and 30 in scan order. A join occurs when
the next mask overlaps the current intersection. Keep the
intersection then, and start afresh on the next mask otherwise.

**If d ≤ 4 throughout the interval, the prefix on 29 and 30 has
at least 22 cells when u = 0, and at least 19 when u ≤ 1.**
A cell here means one pair of expanded bytes, including a pair in
Byte mode. These are necessary counts. Sharpness and historical
priority are open.

## Order until the last cell

The first word on 29 leaves one unmatched high byte. A sign
crossing at that word cannot skip even one byte and still leave
a positive lead. Every expanded word in this interval emits only
high bytes. No first ASCII rotation is possible, and no low base
byte can match. An end crossing on C is excluded by the
[last-group test](LAST_GROUP.md). By the [ordered suffix
bound](ROUND_PRICE.md), C needs at least three d below 87 words.
This leaves at most one through the final S.

Enumerate the unmatched queue q exactly. For each base word x and
expanded pair y, require q+y = x+r with r nonempty. With one d
available, x has at most two bytes. It can include the first
byte of y when q has length one. Carry the previous mask
intersection, phase (29, S before the mark, or S after it),
d spent and joins used. Test entry to C after every marked S
prefix. With k cells left before C, if at least 2k bytes remain
in q, its first 2k bytes must contain B7 unless the mark has
already appeared. Every admissible high base spelling of the
dot contains B7. This is the only lookahead.

| Maximum cells | Maximum joins | Noninitial states summed over depths | Distinct C queues |
|---:|---:|---:|---:|
| 21 | 0 | 262,397 | 97 |
| 18 | 1 | 317,722 | 141 |

Every marked state costs exactly one d, leaving at most three.
Even the relaxed [two-byte test](PAIR_L.md) then forces page 22.

## Circular order after the last cell

At exact alignment the final C rule has x = q+y. The verifier
checks that q is a single letter then and this rule costs one d.
Before that, a C step replaces a prefix of the queue by one byte
and rotates it to the back. On a circle this merges consecutive
letters in their existing order. Forget the required timing.
Each resulting letter comes from a contiguous block of the initial
circle. Cutting at a boundary of the last merge gives one linear
rotation of the entire initial queue, including the case of a
single original letter.

Close all unary substitutions transitively for free. On each
nonempty substring tabulate the least d to reduce it to each
possible letter. Combine every split into two or three positive
pieces with a matching rule, then apply unary closure. Costs above
two can be dropped, since the final rule costs one. Test every
rotation for any possible final letter. Even this relaxation has
**zero survivors** in either row. No cap on the number of unary
moves is used.

## Use in the price search

[Retained labels](SHORT_LABELS.md) and the [20-unit Shift JIS
bound](SHIFT_EXIT.md) force this form for forward intervals with
80 or 92 opening bits at d ≤ 4. With 80, count only native cells.
With 92, add at most t more for Byte on 29. For instance, the
10-M test at 544 bits allows four native cells, 12 excess bytes,
38 Byte words and no joins. All 16 possible prefix cells together
are insufficient. This removes the 779th retained pattern before
any queue visits in either direction.

Run `python3 cyclic_g.py` with assertions and the [earlier
checks](README.md). The search flag is `-DQR_CYCLIC_G`.
