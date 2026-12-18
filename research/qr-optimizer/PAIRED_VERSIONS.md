# Exact destination versions with independent readers

For **each** of the 40 starting versions and four correction levels,
the [version table](VERSIONS.md) remains exact for the larger
[paired optimizer](paired.py). For instance, among inputs requiring
40-L in the original base grammar the smallest possible destination
is 16-L. The [40-L](out/aggregate/40-L.png) and
[16-L](out/aggregate/16-L.png) symbols carry identical text and
565 raw bytes. This is an extremum over inputs, so individual cases
may need larger symbols.

Use the [paired area proof's assumptions](OFFSET_COST.md), including
clean text, one JS word per scalar, fixed bytes and the two pinned
readers. The original expanded plans remain available. A declared
route with identical scalar boundaries in both readers can be copied
at no greater price by the expanded optimizer. Only a change of
boundaries needs an additional lower bound.

## Paying for five essential blocks

Let X be the minimum original base price at width i and Y the
paired price at width j. Use s = 4 for narrow i and 5 otherwise.
By the [aggregate price inequality](AGGREGATE.md), in sY − X
each Byte byte pays at least zero and each native cell pays at
least a = 13s − (8s + 8). Each declaration pays 12s. Each
non-packed segment contributes its header multiplied by s.

The [boundary proof](BLOCK_FLOOR.md) gives at least five distinct
essential blocks. Let k = s(12 + Hⱼ(Kanji)) + a, and define h
similarly for Hanzi. The first four nonterminal blocks can be
chosen to include at least two with Hanzi. Each remaining block
pays at least k. This includes a block essential only for packing
on assignment 25. It has at least two packed characters. Two
Numeric characters cost seven body bits and two Alphanumeric
cost eleven. With both modes present there are at least ten body
bits and another header. Subtract the base copy of each header
and one copy of the payload. The [checker](paired_versions.py)
verifies the minimum exceeds or equals k for all nine width pairs.

The terminal block has at least three native cells, one Kanji
header and one Hanzi header. Put

    R = 2h + 2k + s(12 + Hⱼ(Kanji) + Hⱼ(Hanzi)) + 3a.

Consequently sY − X ≥ R and, with any Byte data,
**sY − X ≥ R + s Hⱼ(Byte)**. For narrow widths this gives
4Y − X ≥ 708 with Byte. For middle widths it gives 5Y − X ≥ 999.
These are lower bounds on the extra cost, without a claim of
equality in the constants.

## Version check

For base version b and proposed destination v below the
[attained version](out/paired-versions.csv), take i at b−1 and j at v.
Write P and Q for their respective capacities. Success would require
X > P and Y ≤ Q, so sQ − P must strictly exceed the applicable bound.
The closest Byte case is 10-L → 4-L, where 4 × 640 − 1,856 = 704.

Without Byte there is just one surviving case, again 10-L → 4-L.
The five declarations alone use 60 bits. Charging native cells
at 8s + 8 base bits per 13 candidate bits and packed segments at
less than twice their price gives 13X ≤ (8s + 8)(Y − 60).
Hence X ≤ 1,784 there, contradicting X > 1,856.

The [replay](out/replay-paired-versions.txt) excludes all 1,211
smaller destinations. The constructions in the original version
table provide matching upper bounds. Historical priority of these
derivations remains unverified.

```sh
export PYTHONPATH="$PWD/.deps:."
python3 -B block_floor.py
python3 -B paired_versions.py
```
