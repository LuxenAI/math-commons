# A sharp area bound with common word boundaries

Compare automatic (no ECI) to explicitly declared Model 2 QR under the
[pinned readers](PROJECTION.md). Keep the text, C++ bytes and correction
level fixed. For the common-word class below, removing the declaration
requirement saves at most **20 versions**. Both the version and area bounds
hold without a prescribed prefix, suffix, peak lead or number of excursions.

| Level | Minimum remaining grid area | Declared version | Automatic version |
|---|---:|---:|---:|
| L, M, Q | 529/1849 | 28 | 13 |
| H | 8649/29929 | 39 | 19 |

[Alternating · and 汉](HANZI.md) in native Hanzi attains these area limits. Other
lengths of the same construction realize the 20-version limit.

## Hypotheses and price inequality

Use nonempty clean BMP text without a BOM, U+FFFD or normalization.
Let an automatic plan fit version u with A unpadded bits. Split it into
one scalar per word. Both readers must give the intended scalar for each
word with the same byte boundaries, using ordinary native cells, literal
packed characters, or Byte units under the common C++ guess 3, 20 or 26.
The whole automatic plan must work, including the actual JS segment guesses.
Suppose a [declared word path](CORE.md#model-and-replay) also exists over
the same byte words, with one JS scalar per word. It may change all pages,
modes and segment boundaries. C++ may disagree on every interior cut.
Require the declared comparison to fit some version.

For any candidate declared version v ≥ u, take q = 43 through version
26 and q = 45 thereafter. There exists a declared plan, using the counts
at v, of unpadded price D satisfying

    13 D ≤ q A − 156.

Consequently whenever the right side fits 13 times the capacity at v,
the best declared version is at most v. If no such v exists, use 40.
This bound also applies to broader declared competitors. To compare full
minima, require the shared-word hypothesis for an automatic plan attaining
the minimum automatic version. The argument does not assume every
arbitrary decoder agreement has these word boundaries.

The [checker](core_shared_rate.py) scans all 160 capacities and uses the
actual grid sides 17 + 4v and 17 + 4u. It uses middle-width costs also as
upper bounds at narrow widths. Every automatic count fits at v. When
recoding part of a Byte segment as packed data, the packed count also
fits. In the middle band the entire capacity through 26-L permits fewer
than 2,048 Byte octets. At narrow and wide widths the original Byte
count or the capacity gives the corresponding bound. A native cell can
always be emitted alone.

### When alignment follows from the data

The [automatic alignment proof](CORE_AUTO_ALIGN.md) supplies the first
alignment for clean automatic streams. For native cells mixed with printable
ASCII the [19-state proof](CORE_NATIVE_ASCII.md) supplies the second.
Any undeclared prefix of the declared competitor in that case contains
only ASCII. Its JS Byte guesses copy that ASCII, and C++ uses Latin-1.
It can be converted to explicit 3 to give a declared word path before
applying this argument. The price comparison constructs a new path and
does not use the cost of that preliminary conversion. The resulting
bounds thus apply whenever a minimum automatic version can be attained
using only native cells and printable ASCII, with some declared fit.
C++ boundaries in the declared competitor remain unrestricted.

## Constructing a declaration

Keep the original declared assignment wherever changing it could affect
the conversion of the whole C++ block. Adjacent equal assignments do not
need a new declaration. A repeated assignment separated by empty operations
can be joined at the complete character boundary. Normalize assignment
aliases to their short forms. Charge 12 bits at each fresh declaration.

* An automatic Hanzi or Kanji word can be written in that native mode
  under the given declaration. This costs at most q or q − 4 respectively,
  including its own header and declaration.
* Every clean automatic Shift JIS double in Byte mode also works as
  Kanji or has no matching declared JS word. The checker exhausts the
  6,872 compatible cells and seven exceptions, including `81 5F`.
  Write these doubles as Kanji under their given declarations.
* A non-ASCII canonical UTF-8 unit in Byte mode must be a declared
  UTF-8 Byte word. For two-byte units the checker tests the alternative
  native and Byte readings, including 20, 28 and 29. Longer units are
  immediate from the word model. A fresh UTF-8 unit cannot continue a
  prefix. Clean Latin-1 Byte units and Shift JIS singleton bytes also
  have matching literal readings whenever they enter C++ at a complete
  boundary. The checker compares the declared JS possibilities on all
  short pages with the C++ results.
* Call the 45 QR alphanumeric characters P. A P singleton under ECI
  25 is packed and gives one byte of a UTF-16BE scalar. Call these
  positions losses. Every other P singleton is copied. Indeed a pending
  Shift JIS prefix can close only on an inactive singleton by the
  [inactive-character invariant](CORE.md#reducing-a-core-to-a-queue).
  The queued inactive character comes from the first byte of the word
  opening the shift and is halfwidth, outside P. A UTF-8 prefix cannot
  be continued by ASCII. The other assignments copy these literals.
* No digit or punctuation in P can be lost. Every P output of C++ is
  its single literal byte. This follows by the one- and two-byte checks,
  the absence of zero bytes and canonical UTF-8. All non-ASCII automatic
  words have every byte at least 64. The P characters below 64 therefore
  have no other source and their counts must be preserved. Losses are
  uppercase letters.

Use Numeric for a whole automatic Numeric segment. In an automatic
Alphanumeric segment, group copied letters under one ordinary page and
losses under 25, all in Alphanumeric. In an automatic Byte segment, write
the ordinary contiguous pieces in Byte on the common guess assignment
and loss groups in Alphanumeric on 25. Shift JIS doubles are handled as
above. Replacing complete copies preserves the rest of C++ conversion.
A halfwidth singleton closing a Shift JIS prefix retains page 20, and
any UTF-16BE prefix is preserved unchanged. The projected ordinary
Byte pieces use explicit literal decoders, so there is no new guess.

An interior loss group between ordinary copies has even length at least
two. A one-letter loss group anywhere must touch another word on 25,
as its single byte cannot make a UTF-16BE scalar alone. Credit 12 bits
of saved declaration to each such singleton. If two singletons claim
the same boundary between segments, both are Alphanumeric on 25 and
can be emitted together. Their saved declaration and one saved header
pay both credits. Two letters fit all counts.

## Charging the segments

Write a = q/13 and call a times the automatic price minus the constructed
declared price the margin. Define the following constants in bits.
All the arithmetic inequalities below are checked as rational numbers.

    g = 12 + declared Alphanumeric header + 1/2
    b = (a − 1) 11/2
    h = 2g − 3b
    x = 8a − 40
    y = 2(8a − 11/2) − g
    z = 8a − 11/2 − g + 12
    K = 16a − (q − 4)

The half bit in g covers packed rounding. Here x < 0 < z ≤ y, x+y ≥ 0,
and h is 220/13 or 239/13. A native segment has margin at least 12a
from its header alone. A Numeric segment has margin at least
14a minus its declared header and 12-bit declaration.

For one automatic Alphanumeric segment with k ≥ 1 surviving blocks of
copied characters, credit h for each of its k − 1 internal splits.
A copy block has length at least one, a separating loss block at least
two. Together their added contribution is at least 3b − 2g = −h.
An optional loss group at either end contributes at least b − g + 12
by the singleton credit or the presence of a second letter. The corrected
margin is therefore at least

    13a + b − g − 2 max(0, g − b − 12).

If all characters are lost, even debiting h leaves at least
13a + b − g + min(12,b) − h.

Inside an automatic Byte segment, consider an interval between consecutive
Shift JIS doubles, also allowing the intervals at the two ends. In the
Latin-1 and UTF-8 cases use the entire segment. An ordinary block of r
bytes gives margin at least 8(a − 1)r − 32, hence at least x. A loss
group contributes at least z for a singleton or y for at least two.
Pair each interior loss group with the next ordinary block. Since
x+y ≥ 0, the entire interval costs at most one deficit x. Each UTF-8
three-byte word contributes at least another 16(a − 1) beyond this
bound, since just one byte sufficed for the count of its block.

## Paying for the split credits

**Latin-1 or UTF-8 guess, including no Byte segments.** Each split in
an automatic Alphanumeric segment gives a distinct P character immediately
preceded in the C++ output by a UTF-16BE pair of uppercase letters, hence
by a scalar in U+4141 through U+5A5A. In the common target that scalar
must end a native segment or use a three-byte UTF-8 word. A native segment
can pay for at most one such split and retains 12a − h. The extra UTF-8
credit covers h. Thus no arbitrary lead or crossing of the text positions
can invalidate the charge.

**Shift JIS guess.** For each automatic segment let Δ equal its number
of surviving blocks of copied P characters minus its original number
of P runs. The sum of Δ is at most zero. Indeed, in the whole input
each gap between surviving blocks has at least one non-P output in C++.
Between copied P bytes there is either a loss or a non-P word. A loss
contributes to a non-P scalar. A non-P word has a non-P byte and every
P output consists of its one literal byte. The copied bytes themselves
are complete C++ units. Thus there are at most as many surviving blocks
as P runs in the common text. Counting runs separately by segment can
only decrease the difference, since every copied join across a boundary
was already a join of P characters.

Add hΔ to each segment's margin. This gives exactly the corrections
already allowed for Alphanumeric. For a Byte interval containing a loss,
the [core endpoint proof](CORE.md) puts all its singletons within one
excursion, as the opening and closing words have two bytes. Inside such
a stretch every singleton is in P, except possibly the first. Indeed an
inactive queued singleton must be the pending halfwidth character in
a Shift JIS shift. It requires an immediately preceding two-byte word,
since no singleton can open or retain that shift. A nonpacked ASCII
singleton is inactive as well. An empty queue with pending 25 or 26
cannot match such a singleton. Thus the interval has a negative correction
only if all its P characters are lost. A possible leading halfwidth byte
in this case shares its assignment with the preceding word, saving 12
more bits. Intervals without losses need no correction. A lower bound
on every corrected interval is therefore

    L = min(x, z − h, x + z + 12 − h).

Each Shift JIS double supplies at least K. Since K+L ≥ 0 and there is
at most one more interval than doubles, the corrected Byte margin is
at least 12a + L.

In either case each corrected margin is at least 12 bits, and the
corrections have not increased the total. At least one segment exists.
This proves the inequality.

## Replay

Run from the project root with the [pinned dependencies](CORE_ORDER.md#replay).

```sh
PYTHONPATH=.deps:. python3 -B core_shared_rate.py
```

The [log](out/replay-core-shared-rate.txt) includes the conversion
checks, rational bounds and all four grid minima.
