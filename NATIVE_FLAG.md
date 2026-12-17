# A QR cut that tracks the preceding middle dot

This [variant](native_flag.py) lets the [moving cut](NATIVE_BIAS.md)
use the reader state at each position of the queue. The [history
test](NATIVE_COVER.md) still checks whether any sufficiently cheap
shift can ever leave a specified set of residuals. Both tests allow
an arbitrary lead. They use the same 13,977 declared cells and the
same text, raw C++ bytes and correction level as the [carry
proof](NATIVE_CARRY.md).

## An adjustment with local updates

The bit i records whether the preceding unambiguous character was
a middle dot. Passing a dual character leaves it unchanged. A middle
dot sets it, and every other unambiguous character clears it. Let
o be the result of scanning the queue Q from i. These are the two
reader flags. Given a pending UTF-8 prefix index p, set

    T = P(p,i,o) + Σ V(c, flag just before c)
    B = clamp(floor(T / d), −255b, 255b).

The sum visits every queued scalar c from left to right. The weight
file starts with d, then index and signed coefficient pairs. P has
index 4p + 2i + o and V has index 1476 + 2c + flag. Missing entries
are zero. Use [d = 52,800](native_flag.txt) with b = 4,440 for wide
aligned and middle competing widths. For [middle widths on both
sides](NATIVE_BANDS.md) use [d = 86,000](native_flag_middle.txt)
and b = 6,364.

Removing the head c changes i to the flag just after c. Every scalar
already in the remaining tail keeps its previous input flag, so all
its contributions cancel. Subtract the head, append at most two new
scalars starting from o and update P. For a matched character at
empty queue both flags change together, with no scalar contribution.

For each retained transition from q to r the checker verifies

    T(r) − T(q) ≤ d · (G(q) − G(r)).

Here G is the [adjusted suffix price](NATIVE_CARRY.md). The checker
groups changes only after incorporating the exact queue potential
change from that transition. The remaining term depends on the two
flag pairs, the transition label and the suffix label. Thus 515,810
local cases give 317 maxima, each compared with 57 suffix labels.
All 18,069 inequalities pass for each file. The smallest slack is zero.
The reverse increments are nonnegative integers, so division with
floor and clipping preserve the inequality for B. Both thresholds
exceed the clip plus the necessary root allowance. This gives the
monotonicity and initial labels required by the moving cut.

For discovery, sample one quarter of the labels by hash within 27
price units of a smaller split, ignoring saturated cases. The sample
splits used 495 and 647, or 490 and 655 for two middle prices. Start
with the unconditioned weights and optimize the difference of the
mean adjustments between the samples, allowing changes up to 12b per
coefficient in normalized units. Scale the correction by 0.9999 and
round. Repair residual violations with integer changes of at most
three units in the numerator. Only the integer checks are needed
for the proof.

## Checks

The [audit](native_flag_audit.py) recovers emitted characters from
cell bytes and QR modes. For each price choice it checks 1,007,310
concrete queue updates and independently replays both search directions
at a small threshold with a Python heap. All label and cut counts
match C++17. The larger controls include the history bit.

| Widths for aligned and competing routes | Strict cutoff | Forward labels | Reverse labels |
|---|---:|---:|---:|
| Wide and middle | 5,710 | 1,267,995 | 1,173,096 |
| Middle and middle | 49,235 | 1,111,858 | 1,893,349 |

Use the [pinned setup](CORE_ORDER.md#replay).

    PYTHONPATH=.deps:. python3 -B native_flag_audit.py
    PYTHONPATH=.deps:. python3 -B native_flag.py 5710 476
    PYTHONPATH=.deps:. python3 -B native_flag.py --both 49235 475

## Exact unrestricted middle score

The [full run](out/replay-native-coverage.txt) splits 888 × 7,301
at 2,766,120 and 3,717,168. It visits 160,292,929 forward and
124,402,109 reverse labels with peak completed leads 12 and 11.
These are observations. Neither is a search limit. None of the
187,029,476 long crossing fingerprints matches. Of 52 short
comparisons, four join below the cutoff, each with both histories
inside the candidate set. The minimum joined score is 6,449,544,
equal to 888 × 7,263.

By the [history argument](NATIVE_COVER.md) every shift with
5Ymid − 2Xwide below 7,301 stays inside the 629 residuals.
Exactly 155 residuals occur on such paths. This proves the
[minimum and classification](NATIVE_SCORE.md) at any lead.
It also [excludes all smaller grids](NATIVE_RECORDS.md) for
aligned starts at versions 28 through 40 when combined with the
wide inequality.

    PYTHONPATH=.deps:. python3 -B native_flag.py 7301 623
