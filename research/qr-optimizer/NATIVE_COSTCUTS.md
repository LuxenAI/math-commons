# A one-bit exclusion for strict native QR at Q

**An input requiring 28-Q when aligned cannot fit 23-Q** even
when C++ may finish arbitrarily many characters ahead of JavaScript.
The aligned minimum X must be at least 6,465 bits. At middle
widths any competing price Y must satisfy

    43Y − 29X ≥ 23,732.

Thus Y is at least 4,913 bits. Version 23-Q holds 4,912.
The [integral refinement](NATIVE_RUN_GRID.md) raises the bound
to 4,914 bits and excludes a further 18 version pairs.

Use the [strict native contract](NATIVE_UNBOUNDED.md) throughout.
The 13,976 eligible cells exclude the middle dot. Both plans require
an ECI declaration and keep the same Unicode text, two prescribed
raw bytes per character and error correction level. Every character
must end at the same boundary for both readers in the aligned plan.
The competitor need only agree at the end.

## A more precise cost for splitting a run

A shift leaves a common boundary and ends at the next one with
no pending UTF-8 prefix. Let n count cells, r count native mode
runs and e count assignment runs in the competing plan. Count
assignment changes inside a Kanji mode run as jK and changes
inside a Hanzi mode run as jH. Such changes require an extra
header. At middle widths the Kanji header takes 14 bits and
the Hanzi header takes 18 because it includes the subset field.

The [search](native_costcuts.cpp) proves every shift satisfies

    D = 91(n − r) + 258e + 301jK + 387jH ≥ 11,852.

Write A = 41 at middle aligned widths and 43 at wide widths.
Write B = 29 at middle competing widths and 31 at wide widths.
The [run identity](NATIVE_LIFT.md) applies. Every shift starts
and ends in Hanzi, giving one extra Hanzi run, so

    AY − BX ≥ (A − B)(13(n − r) + 2) + A(12e + 14jK + 18jH).

For the width pairs used below, 7A times 12, 14 and 18 respectively
are at least (A − B) times 258, 301 and 387. Therefore

    7(AY − BX) ≥ (A − B)(D + 14) ≥ (A − B) × 11,866.

The mandatory opener on 15 and closer on 26 cannot share an ECI
with adjacent aligned stretches or with one another. The competing
prices add across the pieces. Concatenating compatible aligned plans
upper bounds X. A nonempty aligned stretch contributes nonnegative
weight since its runs at wide widths add at most two bits per run
over middle widths. Each such run costs at least 39 bits including
its declaration at middle widths. A version reduction needs a shift,
so the inequality applies to the whole input.

## Separating the two searches

Use the [local rule generator](native_limit.py) with the
[strict filter](native_unbounded.py). This gives 167,358 rules.
Keep the exact queue of completed characters and exact pending UTF-8
prefix. Each forward step removes the head and appends zero, one
or two characters according to a matching rule. The special rules
at an empty queue use no head. A reverse step removes a matching
suffix and restores the head or, for a special rule, requires an
empty queue. The state also remembers the last page and mode on
the forward side, or the first page and mode on the reverse side.

Charge 258 for the initial assignment, then use these nonnegative
charges on adjacent cells.

| Boundary | Cost |
|---|---:|
| New mode, same page | 0 |
| Same mode, same page | 91 |
| New mode, new page | 258 |
| Same Kanji mode, new page | 91 + 258 + 301 |
| Same Hanzi mode, new page | 91 + 258 + 387 |

Process labels in increasing integer cost, including new labels
at the current cost before advancing. Retain the cheapest cost for
each exact state. The forward search starts with ± queued after
the opener ” on 15. The reverse search starts at the empty terminal
and pays only internal boundary costs. Each search expands every
retained label. The temporary queue buffer is checked by assertion
at every expansion and can hold every one-step successor. No
transition is discarded on account of its lead.

| Side | Exclusive limit | Retained labels | Largest retained lead |
|---|---:|---:|---:|
| Prefix | 5,780 | 11,969,859 | 16 |
| Suffix | 6,072 | 11,070,879 | 17 |

No retained forward state is terminal. For each forward extension
meeting or crossing 5,780 record the queue and pending prefix after
the step. For this intersection test alone, drop the page and mode
and store a 64-bit fingerprint. There are 19,442,928 distinct
fingerprints. None occurs on the retained suffix side. A collision
could create an apparent match, so disjoint fingerprints suffice
without any probabilistic assumption. The label searches compare
the full states.

If a shift cost less than 11,852, walk along it using minimum
prefix costs at each state. A cheaper prefix preserves the next
charge because the state includes the page and mode. Either a
terminal is retained or an extension from such a minimum crosses
5,780. At that crossing the actual prefix has spent at least
5,780. The remaining suffix has internal cost less than 6,072.
The reverse search must therefore reach the recorded residual.
Both possibilities contradict the checks.

## Capacity consequences

For a reduction from v to u, price the aligned plan at v − 1
and the competing plan at u. Use middle widths in place of any
narrow aligned widths, which can only raise X. For narrow competing
widths use the [three-bit allowance](NATIVE_WINDOWS.md) per segment,
at most three times floor(capacity / 25) bits. The [driver](native_costcuts.py)
checks all 3,120 pairs. The number surviving the necessary test falls
from 467 to 424. The earlier [six-version ceiling](NATIVE_UNBOUNDED.md)
still holds. Of the survivors, 20 would save six versions.

| Level | Earlier ceiling | New ceiling | Pair at new ceiling |
|---|---:|---:|---:|
| L | 32.83% | 31.97% | 30 → 24 |
| M | 31.97% | 31.15% | 31 → 25 |
| Q | 30.36% | 27.81% | 29 → 24 |
| H | 30.36% | 26.36% | 31 → 26 |

Percentages round to the nearest hundredth. The [replay](out/replay-native-costcuts.txt)
lists the exact fractions and remaining six-version pairs. These
are upper bounds on grid area saved, with no quiet zone included.
A six-version witness remains open.

With C++17 and the [pinned packages](CORE_ORDER.md#replay) run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_costcuts.py
