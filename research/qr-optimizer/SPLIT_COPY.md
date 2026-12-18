# How many Byte openings can a copied digit run cost?

A declared copy of the base can keep the expanded plan's Numeric
and Alphanumeric runs without repeating any ECI declarations.
This yields a bound on the number of base Kanji cells and a test
for ruling out whole price profiles. It works for internal runs,
even when some ASCII remains in Byte mode. The earlier [endpoint
test](EXPANDED_PRICES.md#where-digits-can-occur) remains useful when
it is known that a neutral run is at the very edge.

## Inequality

Fix one text and one payload with at least one non-ASCII scalar
under the [paired grammars](README.md). Relax count limits for
the narrow prices. Choose a valid base word factorization and let

* N count all bytes and R count the greedy common-assignment runs
  on the non-ASCII words, as in [WIDTHS.md](WIDTHS.md).
* u count non-ASCII words minus R. K counts Kanji-eligible base
  words. Write G = 8N+24R.
* The expanded plan has q Numeric or Alphanumeric segments, a
  ASCII characters altogether, and o ASCII characters encoded in
  Byte. Write P for the full narrow price of the q segments plus
  8o. ASCII is one identical byte on both sides.
* E = min(q,u+o). Let X be the minimum narrow base price.

Then

    X ≤ G − 8a + P + 12E − 3 max(0,K−u−o+E).

For a necessary threshold X ≥ x put L = G−8a+P+12E−x.
A negative L is impossible. Otherwise

    K ≤ floor(L/3) + u + o − E.

One can take the smaller of this and the [ordinary bound](NARROW_L.md)
floor((G−x)/3)+u+a. These are necessary conditions for attaining
a given base price, so a failure gives a lower bound on the
expanded price when every cheaper profile has been eliminated.

## Proof

Assign all ASCII to neighboring Byte runs in the greedy cover.
Every assigned run originally contains at least one non-ASCII
word. Copy the q neutral segments back into this string of runs
in their original positions. No neutral segment needs a change
of assignment. Keep the assignment through each interruption and
shift a declaration if needed. If there are R+e nonempty Byte
pieces, e ≤ q since removing one interval increases the number
of pieces by at most one. Also e ≤ u+o because just R+u+o words
are still in Byte. Thus e ≤ E. Each extra piece needs only
12 header bits. No second declaration is required within a run.

For the UTF-8 start rule, [the greedy copy](BOUND224.md) keeps
any U+FEFF with its preceding UTF-8 unit. A preceding non-ASCII
word spelled in UTF-8 has no other assignment on those same
bytes. A preceding ASCII word can be put at the front of the
UTF-8 run. Copying the neutral segments cannot expose a leading
U+FEFF. Its only expanded spelling is also UTF-8 Byte and it
could not immediately follow such a segment in the expanded plan.

Each Byte piece of length w in words contributes w−1 to the sum
of within-piece joins, now exactly u+o−e. A piece that contains
something other than Kanji has at most w−1 Kanji words. Hence
at least max(0,K−u−o+e) Kanji words are in pure pieces. Use
Kanji for each such piece. Its assignment is 20, its narrow
header has the same price as Byte, and it saves three body bits
per word. The resulting bound is increasing in e, since an extra
opening costs 12 and increases the guaranteed saving by at most
three. Substitution of E proves both formulas.

## Attainment and replay

The eight zeros in each run cost 41 bits in Numeric. The two
non-ASCII words use hex D8 for `ط` and 89 77 for `駅`.

| Text | G | q | E | K | X | Grid at H |
|---|---:|---:|---:|---:|---:|---:|
| ط00000000ط | 104 | 1 | 1 | 0 | 93 | 25×25 |
| 駅00000000駅ط | 152 | 1 | 1 | 2 | 135 | 29×29 |
| 駅00000000駅00000000駅ط | 232 | 2 | 2 | 3 | 201 | 29×29 |
| ط00000000z00000000ط | 176 | 2 | 2 | 0 | 154 | 29×29 |
| ط00000000駅 | 136 | 1 | 0 | 1 | 110 | 25×25 |

All five attain the inequality. In the fourth row a single Byte
ASCII character between the two digit runs requires the second
opening. Omitting o from E would incorrectly predict at most 142.
In the last row the digits already lie on an assignment boundary.
Both encoders reach the listed prices. Both readers verify the
text and H level. ZXing C++ additionally verifies all the bytes.

## Effect on version 10 profiles

After applying the [mixed block bound](NEUTRAL_BLOCKS.md), the
split test removes the additional profiles in column three. The
Kanji cap is used in the header patterns. GB tests retain their
separate bound. The complete search still needs to check all
remaining cases.

| Ceiling | Removed by width | Removed by split | Remaining profiles | GB tests | Header patterns |
|---|---:|---:|---:|---:|---:|
| Q 443 | 840 | 4,080 | 18,147 | 72 | 2,259 |
| Q 444 | 1,112 | 4,927 | 21,283 | 111 | 2,762 |
| M 544 | 974 | 3,494 | 17,327 | 253 | 1,826 |
| M 545 | 1,225 | 4,636 | 19,501 | 283 | 1,885 |
| L 656 | 1,819 | 2,421 | 13,670 | 232 | 1,320 |
| L 657 | 2,331 | 3,330 | 15,471 | 284 | 1,389 |

Run `python3 neutral_blocks.py` and `python3 split_copy.py` after
[setup](README.md) for the two filters, symbols and table checks.
See `out/replay-split-copy.txt` and `out/split-copy`. For a full
traversal of a verified price, use for example
`python3 expanded_prices.py --tight --case Q 443`. Without
`--tight` the same command regenerates the original profiles.
