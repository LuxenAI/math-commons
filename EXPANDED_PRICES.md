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

## Replay

Run `python3 hanzi_closure.py`, `python3 singleton_price.py` and
`python3 expanded_prices.py` after the earlier checks in README.md.
Counts below are arithmetic profiles after filtering, then independent
GB tests and retained patterns after pruning. Each retained pattern
is checked in both directions.

| Level | Tested Y | Slack | Profiles | GB tests | Patterns | New floor |
|---|---:|---:|---:|---:|---:|---:|
| L | 643 | 892 | 1,320 | 24 | 68 | 644 |
| M | 530 | 890 | 1,421 | 37 | 95 | 531 |
| H | 343 | 964 | 1,487 | 14 | 201 | 344 |
| H | 344 | 1,014 | 1,877 | 31 | 252 | 345 |
| H | 345 | 1,064 | 2,381 | 25 | 378 | 346 |

The bounds concern the named grammars. Priority over published and
unpublished work has not been established.
