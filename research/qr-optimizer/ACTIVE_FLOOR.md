# A stronger expanded-price bound from the queue invariant

For any [paired declared plan](paired.py) with individually copyable
JS words, the paired price Y is at least **39/127 of the wide expanded
price X**, before charging a single declaration. Include arbitrary
lead changes and unfinished C++ scalars. Use the [same conditions as
the count bound](COUNT_FLOOR.md). Each JS scalar and its actual raw
spelling must have an aligned declared copy. This excludes the twelve
implicit-only Hanzi words.

Put A = 312 and choose B from (919, 972, 1016) by the count widths
of the expanded optimizer. For E actual declarations,

    B(Y − 12E) ≥ A X + Σ m(mode).

The margins in the sum are positive and are counted once per paired
data segment. The [verifier](active_floor.py) prints them for all
nine pairs of count widths. Under the further condition of differing
reader boundaries, the [14-block theorem](QUEUE_FLOOR.md) gives,
for example, **1016 Y ≥ 312 X + 258960** for middle Y and wide X.

| Input | Wide X | Paired Y | Prior count bound | New count bound |
|---|---:|---:|---:|---:|
| [Four, 14 copies](LEAD_FOUR.md) | 23,169 | 13,869 | 10,847 | 11,089 |
| [Two, 34 copies](PULSE_EXIT.md) | 21,696 | 10,174 | 8,880 | 9,003 |
| [All modes, 36 copies](ALL_MODES.md) | 23,134 | 10,960 | 9,429 | 9,565 |

The last two columns condition on each plan's observed counts. For
the middle row the width and divergence inequality alone gives
6,918. Run `PYTHONPATH=.deps:. python3 -B active_floor.py` after
the queue and count checks. See the [recorded output](out/replay-active-floor.txt).
Sharpness and historical priority are unverified.

## Charging actual transitions

Assign each scalar c a nonpositive integer f(c). For every JS word
charge δ equal to the sum of f over the C++ scalars completed during
the word, less f(c) for the JS scalar. Equality of the two complete
strings makes the sum of all charges zero.

The previous proof used the full range of f to bound a single charge.
Here the range can exceed 11. For example f(⒘) = 0 and f(▼) = −27.
We bound the charge on every possible **transition** instead. This
allows a drop of two units for each matched Hanzi pair while retaining
the upper bound of 11 per unmatched native word.

Use the [inactive count proof](QUEUE_FLOOR.md) with only the permitted
native words. A scalar is active if it has a permitted Kanji or Hanzi
spelling or is in the packed alphabet. Shift JIS two-byte Byte words
are Kanji options, so the same proof applies unchanged. At a JS
boundary no queued scalar is inactive except the single halfwidth
character during a Shift JIS shift. When a queue is temporarily empty
and a prefix remains on 25 or 26, the next word must be native or
packed. Its first C++ output matches this active JS character.
Consequently outside aligned Byte copies and the halfwidth exception
we may restrict completed outputs to active characters. We set f = 0
on ASCII and ·, and on any other unneeded character.

As in the count proof label ordinary Hanzi 29 and · 30. When the
paired assignment is 30, label all shared Hanzi 30 as well. Within
each Hanzi segment match adjacent 30→29 pairs except on assignment
26, where we match 29→30. The verifier generates inequalities for
the following cases.

* On 30 require δ ≤ −2 for each unshared Hanzi and δ ≤ 0 for
  shared Hanzi. On all other direct pages evaluate every native
  substitution or two-character output, requiring δ ≤ 11 or
  δ ≤ 0 for ·. For every ordinary Hanzi that could follow a dot
  require the sum of the two charges to be at most −2.
* Shift JIS allows aligned substitutions, a shift opening with a
  halfwidth singleton, or continuation of a shift. Require δ ≤ 11
  for all three. During continuation the first byte closes the
  previous pair and the second must be another lead. Bound the
  completion using every active scalar with that Shift JIS final
  byte. Closing the shift requires the inactive single Byte. Give
  each of these halfwidth characters a separate value and require
  δ ≤ 0 on every possible such closing. A native dot cannot occur
  under 20 since A4 is a second halfwidth byte.
* On 25 test the aligned UTF-16BE value. When shifted, the first
  byte ends a scalar and the second begins the next. Use every
  active scalar with the given low byte and check that the next
  high byte admits some active completion. A native dot is excluded
  in either phase. Neither U+A1A4 nor any character with high byte
  A4 is active. As in the queue proof, supplementary scalars occur
  only through identical canonical UTF-8 copies.
* On 26 test a complete aligned word or an unfinished spelling with
  a possible active completion. If the first byte finishes an
  earlier scalar, the second must give packed-alphabet ASCII or
  start another active scalar. If both bytes end a single earlier
  scalar, use the possible three-byte UTF-8 suffixes. A native dot
  A1 A4 always ends a three-byte scalar this way. When the previous
  Hanzi has bytes a,b, a must end a scalar and b must start the
  dot-ending scalar. Require the pair charge to be at most −2 for
  all first completions having final byte a.
* Packed characters are ASCII and have nonpositive charge. Aligned
  Byte copies have zero charge. A shifted two-byte Byte on 20
  is covered by the Kanji check. Its charge is at most 11.

The checker introduces auxiliary upper bounds on f over groups of
possible completions. For example a group can collect all active
scalars with the same UTF-8 final byte. Every inequality takes the
form sum of output values less the input value ≤ an integer cap,
with one group value allowed to replace a completion. Inequalities
from each group to its members ensure the group upper bound.
Integer relaxation constructs a table. A separate final pass checks
every one of the 92,621 inequalities on 14,902 variables.

## Converting the charge to bits

Reuse the [aligned copy and matching argument](COUNT_FLOOR.md). Write
Hᵢ(l) for the expanded header of mode l and Hⱼ(l) for the paired
header. Set C = Hᵢ(13) + 12, t = 1 for narrow i and zero otherwise,
s = 13(B − A), and p = 13(2C − 3t). The relevant identities are

    2p = (2C − t)A − 2s,     11p = s − tA.

Each matched pair has charge at most −2, so the deficit of 2p
after paying for two label changes is covered. An unmatched native
word pays for at most 11p of positive charge. This still permits
the narrow singleton discount accounting and the same correction
for a possible extra switch. Each Hanzi segment leaves margin

    m(13) = B Hⱼ(13) − A C + min(0, s − A C).

For the other modes use m(l) = B Hⱼ(l) − A(12 + Hᵢ(l)) + u(l),
where

    u(8) = s − 11p
    u(1) = 3(B − A)
    u(2) = 5(B − A)
    u(4) = min(8(B − A), 16(B − A) − 11p).

The last line uses the nonpositive charge of a single-byte word.
All contributions are per segment and each additional word there
leaves nonnegative slack. Summing cancels the charges and gives the
claimed inequality.
