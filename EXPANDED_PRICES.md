# Wider ASCII ranges in the version 10 proof

Use the same [two grammars](README.md) and the same text, payload
and correction level in each comparison. The objective is the fewest
unpadded bits in any expanded encoding whose base needs version 10.
We continue from [the preceding exclusions](ADDITIONAL.md). The
[sharp singleton bounds](CLOSURE.md) give a useful shortcut here.

## Separating two kinds of ASCII

Set x to one bit above the version 9 capacity, z to the version 10
capacity and Y to the tested price. The two alternatives outside the
declared incompatible case still fail the checks 8Y < 5x and
4Y − 8 ceil(x/8) < 720. In the declared case the [pressure](PRESSURE.md)
available beyond its required 5,642 is at most

    slack = 50Y − 88 ceil(x/8) − 6(4x−3z) − 5642.

We allow one Numeric or Alphanumeric segment and independently allow
ASCII in Byte mode. Each Byte ASCII character spends 234. Each
neutral segment spends at least 702, as in [the previous calculation](ADDITIONAL.md).
Two such segments would already exceed the allowance. A neutral
segment with a lost header also costs at least 702 + 600, which still
exceeds it. The replay enumerates each allowed neutral length and
packing residue and the number of other ASCII scalars.

After deducting all ASCII data and neutral headers from Y, write the
rest as J + 13h + 8n. The n bytes encode b = n−t non-ASCII Byte
scalars. Let a be the total ASCII count and use the previous u,d.
Then total bytes N = 2h+n+a, runs R = h+b−u, eligible cells U = h+t−d
and greedy cost G = 8N+24R. Use the following necessary inequalities.

    G ≥ x
    8N + 15U + 5a ≥ 4x − 3z
    8R − 6U ≤ z − x

The last is the [width bound](WIDTHS.md). To apply the
[rounded price bound](REPRICE.md), it suffices to check

    8N + 12(h+b+a) + U < x.

Indeed, an implicit middle optimum could be copied to narrow widths.
Charge eight bits per byte plus 12 per scalar. This covers each Byte
opening, each Numeric segment (14 plus at most four data bits per
digit), each Alphanumeric segment (13 plus at most six per character)
and each Kanji segment. A single-cell Hanzi segment needs one more
bit, covered by U. Longer Hanzi segments are cheaper per cell.
Consequently a declaration must occur. Use the rounded bound for
a ≤ 4 or purely digit ASCII. Otherwise keep the coarser inequality.

The score s after deducting all ASCII and neutral contributions is

    s = 50J + 24h + 174t + 264u + 90d − 5642.

The checker requires 0 ≤ s < 1056 on every surviving profile. This
allows at most three exterior joins and one omitted header, even
where the initial slack would allow more. Header dominance and
the omission bounds follow [the earlier proof](ADDITIONAL.md).

## Checking retained headers

* If b ≤ t and J is 76, 84 or 96, a singleton is no longer guaranteed.
  The replay allows the full interval grammar with at least one native
  cell. It does not require an exit through any particular page.
* An omitted 16-bit header needs an omitted Hanzi cell besides the
  retained dot. The omitted segment must be at an endpoint since a
  Hanzi cell cannot disappear as an ASCII rotation. The associated
  assignment must remain at that endpoint, since omitting the ECI
  would cost 600 more points. Thus the first or last retained
  assignment is 29 or 30. The checker separates memoization by
  starting page for these cases. A declaration change on its own
  costs 12 bits.
* For a forced singleton exit at full J = 76, all h native cells
  occur in the mandatory shared Hanzi segment. The initial UTF-8
  parser can inspect up to min(h,31) known bytes. Even if all are
  still pending at the switch, h nonempty base words will consume
  them before the final page. Partial words and all possible joins
  are allowed by the parser.
* The [five-byte closure](CLOSURE.md) excludes every retained pattern
  costing less than 128 header bits with t = 0 and d ≤ 1.
  For example, one 108-bit L pattern allowed 19 cells, 36 non-ASCII
  Byte words, two joins, no excess Byte bytes, at most one d and
  four Kanji. A direct run took 231,803,682 forward visits. The
  closure proof removes this case before starting the search.

## Where digits can occur

A digit in either spelling always uses the same byte. Every byte of
every non-ASCII base or expanded word is at least 64, checked across
the catalogue and both Hanzi tables. Unlisted scalars have only their
high-byte UTF-8 spelling. A positive interval starts with a residual
of a non-ASCII word. Inside the interval an ASCII step rotates the
queue, so no digit can appear for the first time there. This works
also at crossings and in reverse.

Suppose all ASCII forms one Numeric segment of a digits. It must
be outside the interval. If there were data on its far side, the
interval would omit an entire header, costing at least 600 spare
points besides at least 702 for Numeric. This exceeds the available
slack. The digit segment therefore occupies an endpoint. Copy it to
the base plan in Numeric mode and use the greedy Byte cover on the
rest. A leading digit segment cannot expose U+FEFF since that would
also require an invalid initial UTF-8 Byte word in the expanded
spelling. Otherwise [the usual argument](BOUND224.md) covers any
internal U+FEFF. Thus

    X ≤ G − 8a + 14 + ceil(10a/3).

At 346-H this removes a nine-digit candidate with G = 808. Using
Numeric costs just 44 of the 72 bits budgeted for digits. The base
needs at most 780 bits, below the 801 needed to enter version 10.
The first example in `edge_prices.py` attains 780 and 346 on real
symbols, shrinking version 9-H to 5-H. The second, at 347, instead
starts at version 11-H. These controls show why checking both ends
of the starting version matters.

## Keeping the Byte counts after losing one header

At 346-H, keep exact b,t in the branch with J = 112 and 100 bits
retained. This uses flag 4. When a single-byte page ends the
interval, the first retained label is Byte on 26, 28 or 29.
No Kanji segment can adjoin either endpoint with just 12 more bits.
Another ordinary Hanzi header costs 16. At either endpoint, another
Byte segment on the same declared assignment would merge. Dropping
a whole declared group costs at least 24. A missing neutral is
already excluded by the slack. The only way to spend 12 more is
an unmarked Latin-1 prefix in the original direction.

In forward order, the first possible mismatch of that prefix is
C3 versus C3 83, leaving 83 to match. Neither the Latin-1 page nor
the first retained page can supply an initial 83. The omitted
prefix is therefore aligned. In reverse order all omitted words
beyond the final singleton page are singletons, so the base cannot
recover from a strict crossing and they too must be aligned.

Use the [endpoint inequalities](ADDITIONAL.md) with one extra
omitted run allowed for Latin-1. For m non-ASCII Byte words, e
excess Byte bytes and v greedy joins used inside the interval,

    b − m ≤ t − e + u − v + 2.

With UTF-8 first, t − e ≤ d − dᵢ still holds, and b − m ≤ u − v + 3.
Here dᵢ is the d spent inside. For instance a relaxed 100-bit path
used m = 10, e = 2, v = 1 and dᵢ = 2 out of b = 23, t = 3, u = 1
and d = 2. The extra 13 omitted words cannot fit. Once the last
singleton label has consumed the full header budget, the native
count and t cannot increase. The replay tests these constraints
early and uses the [weighted queue bound](QUEUE_PRICES.md) on
high-byte queues ending on page 22.

## Two shortcuts at Q

With only one native cell, no ASCII and d = 0, consider retained
headers of 76 or 88 bits. A terminal must match a two-byte base
word against a singleton. The forward catalogue requires positive
d. In reverse the check in `endpoint_checks` leaves a declared
single-byte assignment C or unmarked Latin-1. The latter requires
83 C3 against C3 and costs one d. With 76 bits the three required
groups end directly in S followed by C, which violates the
[reverse pair bound](PAIR_L.md). With 88 bits the extra header
cannot be another declaration with data. The only native cell is
already the dot. Adjacent identical declared Byte labels can merge.
This leaves only the impossible unmarked ending. The replay uses
these exclusions for long Byte prefixes, testing each retained
price separately.

For full J = 76, b > t, 4 ≤ h ≤ 31 and a ≤ 2, suppose the exit
is on page 20 instead of C. Let f be the excess bytes spent
on that exit. At most t words are multibyte, and at most floor(d/2)
halfwidth singletons differ from their base spelling. The identical
halfwidth ones number at most f + floor(d/2) + u + 1 by counting
separators and saved joins. Consequently

    f ≥ b − t − 2 floor(d/2) − u − 1.

If this forces t − f + u ≤ 10, the [four-cell prefix search](WIDTHS.md)
excludes page 20 in both directions. It is then safe to test only C
using flag 2. At 429-Q the cases (b,t,u,d) = (25,11,1,4) and
(24,12,0,5) force f ≥ 8 and f ≥ 7 respectively.

## Checking complete words in the prefix parser

When parsing a known prefix of the residual bytes, only the final
word can be partial. The replay distinguishes complete base words
from proper prefixes in the tables for assignments 26 and 30. It
also checks that the observed UTF-8 bytes of unlisted identities
use continuation bytes everywhere except at the leading position.
In a reversed partial identity that position can still lie outside
the observed bytes. The preceding, looser parser allowed a partial
word anywhere and also provides a valid exclusion when it finishes.

## Replay

Run `python3 hanzi_closure.py`, `python3 singleton_price.py`,
`python3 expanded_prices.py` and `python3 edge_prices.py` after the earlier checks in README.md.
Counts below are arithmetic profiles after filtering, then independent
GB tests and retained patterns after pruning. Each retained pattern
is checked in both directions.

| Level | Tested Y | Slack | Profiles | GB tests | Patterns | New floor |
|---|---:|---:|---:|---:|---:|---:|
| L | 643 | 892 | 1,320 | 24 | 68 | 644 |
| M | 530 | 890 | 1,421 | 37 | 95 | 531 |
| Q | 429 | 912 | 1,693 | 21 | 205 | 430 |
| H | 343 | 964 | 1,487 | 14 | 201 | 344 |
| H | 344 | 1,014 | 1,877 | 31 | 252 | 345 |
| H | 345 | 1,064 | 2,381 | 25 | 378 | 346 |
| H | 346 | 1,114 | 2,624 | 28 | 402 | 347 |

The [next three checks](H350.md) prove a sharp bound of 350 bits at H.
The bounds concern the named grammars. Priority over published and
unpublished work has not been established.
