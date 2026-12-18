# A two-sided text potential for arbitrary reader leads

Let Y be the price of a [declared paired spelling](paired.py) and
X the [expanded optimum](optimize.py) on the same text and bytes.
Use the [pinned readers and clean text domain](OFFSET_COST.md),
excluding U+FEFF and U+FFFD. Require [a declared aligned copy of
each JS word](COUNT_FLOOR.md), which excludes twelve implicit-only
Hanzi words. Allow all five data modes, arbitrary reader leads and
incomplete C++ characters at JS boundaries. Compare unpadded costs
at independently fixed count widths i for X and j for Y, relaxing
count overflow as before.

With wide X, **Y ≥ (143/431) X**. If any scalar ends at different
raw offsets and Y uses middle widths, then

    4310 Y ≥ 1430 X + 1566344.

At X = 21,696 in the [34-copy example](PULSE_EXIT.md) this requires
at least **7,562 bits** before using that plan's counts. The
[opening bound](OPENING_FLOOR.md) gave 7,085. The actual optimum
at middle widths is 10,174. The table gives upper bounds on
Model 2 grid savings at fixed correction level, excluding the quiet
zone. Sharpness and historical priority are unverified.

| Level | Limiting version pair | Bound, rounded |
|---|---|---:|
| L | 37 → 20 | 65.439853% |
| M | 35 → 19 | 64.911355% |
| Q | 36 → 20 | 63.701246% |
| H | 36 → 20 | 63.701246% |

Run `PYTHONPATH=.deps:. python3 -B flank_floor.py` after the
[active-character](ACTIVE_FLOOR.md), [queue](QUEUE_FLOOR.md) and
[opening](OPENING_FLOOR.md) checks. The [script](flank_floor.py)
constructs integer weights by monotone relaxation on 25,417 variables
and then directly verifies all 191,240 inequalities. See the
[replay](out/replay-flank-floor.txt).

## Charging both neighbors

Write dot for ·. Give a non-dot c weight F(c) when both neighbors
are dots, called flanked, and f(c) elsewhere. Both values vanish
on dot and ASCII. Charge each JS word the sum of the weights of
the C++ scalars completed in its bytes less its own JS weight.
Each reader supplies its own neighboring characters. Equality of
the complete strings makes the total charge zero.

All ordinary weights f are nonpositive. F ≤ f except for **⒘ and ⊙**,
whose ordinary weights are zero and whose flanked weights are 40
and 20. This permits drops of at least 20 along the flanked substitutions

    ⒘  ⊙  ⊥  ￥  ＄  ←  ∩  ℃  →  ∪  ″  ▼

even when a different substitution benefits from an ordinary value
of zero. For a C++ output use the upper bound U = max(f,F) unless
its context is known.

Apply the [active character analysis](ACTIVE_FLOOR.md) with its
separate inactive Shift JIS halfwidth values. Put both weights
zero on other unused characters. The grouped inequalities retain
all possible native completions at either phase on 25, aligned
and shifted on 20, and at each possible UTF-8 suffix on 26. Use these
restrictions on possible positive outputs.

* When a native first byte completes a scalar, prefer f over U
  if the next scalar cannot be a dot. On 25 the second byte
  is nonzero so cannot start the next dot
  00 B7. On 26 it cannot start the next dot unless it is C2.
  For C2 use the full U group.
* Packed ASCII has nonpositive charge. A packed word can change
  its reading only on 25 and neither exceptional scalar ends in a
  packed byte in UTF-16BE. The shifted two-byte Byte case on 20 is
  covered by Kanji. The inactive singleton closing that shift has
  nonpositive charge by the grouped check.

The ordinary native cap is M = 45, with special Hanzi rules below.
Every dot ends on a C++ boundary. A Byte dot copies directly. The
native dot A1 A4 is impossible on 20 or 25 by the active check.
On 26 it always finishes a three-byte scalar. The other active
outputs are ”¤ on 15, ˇ¤ on 21, ・ on 29 and · on 30. A flanked
native word therefore starts aligned. It ends aligned too, since
a following Byte dot or declaration requires alignment, and on
26 an aligned native word cannot leave the single pending byte
required by a following native dot.

## Paying for changed contexts

Each declaration can pay up to 33 charge units at its boundary.
A flanked JS non-dot can use this when a neighboring dot changes
assignment. Only one side of such a boundary can use it. A Byte
dot of length n has zero charge and can give 4nM/13 units to
each neighbor. A declaration covers even the larger half share.
Fractional caps on integer charges are rounded down.

* On 30 an ordinary Hanzi c producing d has f(d) ≤ f(c).
  The only Hanzi output in the exceptional set is ⊙ from ⒘.
  If ⊙ is flanked but ⒘ is not, some neighboring JS non-dot
  must change assignment. Indeed on 30 only a JS dot can give
  a C++ dot. Spend at most 33 at that non-dot boundary. Only
  one side uses 30, and neither JS neighbor is flanked there.
  The residual ordinary charge is nonpositive.
* When both flanking dots use 30, C++ also sees those dots.
  For Hanzi on 30 the bound on F(d) − F(c) is −20 for unshared
  Hanzi or zero for shared. If a neighbor changes assignment,
  the flanked word is at a segment end. Use 17 plus one declaration.
  Kanji uses M with both dots on 30 or M plus one declaration otherwise.
* On 15, 21 and 29, charge a native dot with the Hanzi immediately
  following it in its segment. The sum is at most −20 for either
  JS context. A flanked Kanji preceded by a native dot on that
  assignment may instead combine with this segment-final dot for
  total charge at most M. The dot is unmatched and can be treated
  as having zero charge. For other flanked native words on these
  pages use M plus the preceding declaration or Byte half share.
* On 26 a flanked native uses M plus the following declaration or
  half share. A Hanzi preceding a native dot must end a scalar on
  its first byte and start the dot-ending scalar on its second.
  It cannot be flanked. Check the pair sum ≤ −20 on all compatible
  first completions. For other assignments use M plus both half
  shares or declarations since neither dot can be native there.
* An aligned Byte copy with ordinary JS context uses at most M
  for either exceptional scalar, both of which require at least
  two bytes. Other ordinary copies have nonpositive charge.
  A flanked Byte c starts aligned and copies c. A singleton has
  identical ordinary and flanked weights. For n bytes allow 8nM/13
  on 26. On 20, 28 and 29 also allow one declaration if a neighbor
  changes assignment. Otherwise 20 is impossible, on 28 both Byte
  dots copy, and on 29 combine with the preceding native dot for
  total charge at most M.

## Converting charges to bits

Take A = 1430 and B from (3925,4130,4310) by width i. Write
Hₖ(m) for the data header. Put C = 12 + Hᵢ(13), t = 1 for narrow
i and zero otherwise, p = 13(2C − 3t) and s = 13(B − A). Then

    20p = (2C − t)A − 2s,     Mp = s − tA.

In BY − AX pay p per charge unit. Each declaration leaves
12B − 33p. Each Byte word of length n provides 8n(B − A) ≥
8nMp/13, covering its charge or both half shares. Use the
[aligned copies and opening prices](COUNT_FLOOR.md). Per segment
retain the following positive margins.

    m(13) = B Hⱼ(13) − AC + min(0, s − AC)
    m(l) = B Hⱼ(l) − A(12 + Hᵢ(l)) + u(l)
    u(8) = s − Mp,   u(1) = 3(B − A),   u(2) = 5(B − A),   u(4) = 0.

For Hanzi outside assignment 30 apply the count proof directly,
matching 30→29 switches except on 26 where 29→30 is matched.
Each matched pair has charge ≤ −20 after reserves, each unmatched
29 word charge ≤ M and each unmatched 30 dot charge ≤ 0.

On assignment 30 label dots 30. Label a maximal non-dot run 29
if any cell is unshared, otherwise 30. If both labels occur,
every 30 run contains a dot. Each interior 29 run uses a dot
from the preceding run to help pay for both switches. A singleton
is flanked, giving charge ≤ −20 and the narrow singleton discount
t. Longer runs leave at least 3s including the dot, enough for
both switches. The last 30 run still has a dot worth s. Each of
r = 0, 1 or 2 endpoint 29 runs owes one switch. A singleton there
uses at most 17 after reserves. Longer runs have no flanked word.
The remaining balance is at least

    s + r (s − 17p + tA − CA) ≥ min(0, s − AC).

If only one label occurs there are no switches and every word's
residual charge is at most M. Summing cancels all text charges.

## Divergent endpoints

Choose the first [divergent excursion](QUEUE_MEET.md). Of at least
fourteen essential blocks, the first four and last three cannot
use their declaration reserves.

* The opening ” followed by ± occurs on 15. An earlier aligned
  prefix has zero actual charges. Through three blocks the queue
  check excludes both dot and ⒘, even at internal states. Therefore
  neither neighbor at entries two through four can be dot or ⒘.
  Copy-only blocks just rotate the queue.
* At the start of each of the [last three blocks](QUEUE_FLOOR.md)
  the queue is a singleton from 豈姣粂崖漯蓿考蕉邯驼 or a rotation
  of 蠕宠 or 寰宠. This excludes ⒘ as the next JS character and
  ⊙ as the last C++ output, eliminating the exceptional charge.
  The first two JS characters are non-dots. For a singleton the
  first word either outputs a non-dot first or leaves two UTF-8
  bytes pending and no completed lead, precluding either dot spelling.

The initial Hanzi segment contains only ”, producing ”± with
charge at most −60. This adds AC + 60p over the usual margin.
The terminal triple 豈比亥 or 姣比亥 yields 比亥 in Kanji/Hanzi
or Hanzi/Kanji/Hanzi segments. Only copies can precede it in
that final 26 block and no aligned Hanzi can follow there. Its
charge is at most M from f(豈), f(姣) ≥ −45. The body leaves
3s − Mp, exceeding the Kanji allowance s − Mp by 2s. Restoring
at least one Hanzi deduction AC − s adds at least s + AC
altogether. The extra margin is therefore

    (7 × 33 + 60)p + 2AC + s.

For E declarations and N data segments use E ≥ 14,
N ≥ max(E + 1, 28, 51 − E, 74 − 2E), at least three Hanzi
segments and the [least header costs](OPENING_FLOOR.md).
At wide-to-middle widths each segment leaves at least
20300 + 800(Hⱼ − 14). The coefficient of N after applying
the header bound stays nonnegative. Beyond E = 74 the basic
linear cost increases and the header correction vanishes.
Minimizing yields the stated finite inequality. The verifier
repeats this for all widths.

For an improvement from a to b test width i at version a − 1
and j at b. X ≥ capacity(a − 1) + 1 and Y ≤ capacity(b), at
the same level. As in the [one-lead argument](ONE_AREA.md),
a reduction requires divergence. Test every version pair to
obtain the table above.

## Individual plans

Count reserves only on eligible crossings. A flanked native on
28 can split max(0, U(d) − F(c) − M) equally across the sides,
with d its output. Each share fits the adjacent Byte dot or
declaration. On 20 and 30 skip a reserve if the ordinary
allowance already covers this flanked native, using 17 for
Hanzi on 30. The verifier counts doubled units and caps the
total by the seven-declaration result.

Restore AC − s for each dot-free Hanzi segment beyond the two
already counted at the endpoints. Such a segment uses only
one label. If the final triple has two Hanzi segments, it has
a spare AC − s for the third restoration.

| Input | Wide X | Paired Y | Active bound for plan | Two-sided bound for plan |
|---|---:|---:|---:|---:|
| [Four, 14 copies](LEAD_FOUR.md) | 23,169 | 13,869 | 11,089 | 11,347 |
| [Two, 34 copies](PULSE_EXIT.md) | 21,696 | 10,174 | 9,003 | 9,094 |
| [All modes, 36 copies](ALL_MODES.md) | 23,134 | 10,960 | 9,565 | 9,662 |

These rows use each plan's observed segments and crossings. The
version bounds hold independently of those details.
