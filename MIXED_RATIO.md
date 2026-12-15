# A sharp lower bound for mixed periodic QR encodings

At wide count widths, the paired bit price of a closed period is at
least **199/543** of the expanded optimizer's limiting price. The
constant is sharp over arbitrary scalar leads. When every middle dot
must use a native mode the sharp constant rises to **11/27**, even
with other characters allowed to use Byte or Kanji.

This is a rate theorem. The [505-character example](PULSE_EXIT.md)
has a separate, complete proof covering its head, body and tail.
Historical priority of the rate theorem is unverified.

## Assumptions and statement

Use the [pinned readers](JOINT_FLOOR.md). Take a circular list of
nonempty byte words. Each word gives one JavaScript character c,
using a native Kanji or Hanzi cell or a Byte unit. C++ reads one
character d under the active ECI on those very bytes. Each unit
must decode individually and in its actual concatenation. Require
the list of d's to be the list of c's rotated left by an arbitrary
integer q. The lead q stays fixed within this period.

Use the [one-ahead catalogue](NATIVE_RATIO.md) for the allowed words.
Each c must be a clean non-ASCII BMP scalar other than U+FEFF and
U+FFFD. Each pair of c and its raw word must admit a declared
spelling in the previous expanded optimizer. Numeric and Alphanumeric
cannot occur. The model permits Byte units to share segments.
It excludes changing leads, incomplete scalars at word boundaries
and implicit character-set guesses in the periodic portion.

Let Xᵢ be the limsup of the expanded optimizer's unpadded bit cost
per copy on repeated copies of these exact words and text, prefixed
once with € and byte 80 to force declaration. Use fixed widths i,
relaxing count overflow in this rate calculation. Let Yⱼ be the
paired cost of a period at widths j with cyclic opening costs.
A constant assignment has no recurring declaration cost. If the pair
of assignment and mode stays constant, no data headers recur either.
Changing ECI opens a new segment even when the mode stays the same.
The same lower bound holds in the limit with fixed ends that admit
independent declared copies. The aligned construction below adds only
bounded cost there, and clipping the cycle changes boundedly many
openings.

The infimum of Yⱼ/Xᵢ is Bⱼ/Aᵢ. The following constants give every
pair of widths, in the order 1–9, 10–26, 27–40.

| Class | A | B |
|---|---|---|
| All permitted cells | 485, 521, 543 | 187, 197, 199 |
| No Byte spelling of · | 486, 516, 540 | 212, 216, 220 |

Every comparison keeps text and raw words fixed. The construction
approaching the first row varies q and the input between comparisons.
A physical QR must also establish and clear the lead and fit its
version. The theorem makes no claim that arbitrarily long periods
fit a symbol.

## Proof by two integer potentials

Run `PYTHONPATH=.deps:. python3 -B mixed_ratio.py`. The
[verifier](mixed_ratio.py) rebuilds the character graph from the
two readers. Its [replay](out/replay-mixed-ratio.txt) gives the graph
sizes, extrema and eighteen exact fractions. Only the final integer
inequalities are needed for the proof.

### 1. Charge changes in character height next to middle dots

For each allowed word draw an edge c → d with its mode, assignment
and byte length. The [graph builder](native_ratio.py) regenerates
128,905 edges. Translation by q permutes the positions, so each
used edge lies on a cycle. Of 102,643 edges within strongly connected
components, every one satisfies

    c = ·  if and only if  d = · .

This holds even when · is a Byte unit. Consequently the indicator
Dₖ of a dot at position k is unchanged by translation by q.
For **any** integer function p of a character, with cyclic indices,

    Σₖ (Dₖ₋₁ + Dₖ₊₁) (p(dₖ) − p(cₖ)) = 0.

Indeed the first sum becomes the second after shifting indices by q.
This localizes the charge to neighbors of a dot, where the aligned
encoder may need extra declarations.

The verifier finds p in [−5,0] by integer relaxation. For each
recurrent edge its increment is bounded by the following numbers.

| Edge | Upper bound |
|---|---:|
| Assignment 30, Hanzi outside the shared table | −1 |
| Other assignment-30 cell | 0 |
| Kanji outside assignment 30 | 2 |
| Remaining edges | 5 |

Group edges by assignment, mode, byte length and one of four tags.
The tags distinguish dots, shared non-dot Hanzi, unshared Hanzi and
everything else. For each of the 53 classes retain the actual maximum
increment w. Replacing the increments by w in the identity above
gives a nonnegative sum.

### 2. Construct an aligned copy

Copy each Kanji cell on 20, and each native dot on 30. Copy Byte
units on the same assignment, mapping 27 to 3. The graph check
confirms this is allowed. Take each maximal run of non-dot Hanzi.
If all its cells are shared, use 30 throughout. Otherwise use 29
throughout. This also handles an entirely Hanzi period with no dots
by treating it as one run. At narrow widths a singleton Hanzi
segment on 29 can switch to Byte at a saving of one bit.
All affected cells admit this alternative. Further merges can only
lower the aligned cost.

The state records the current class and aligned assignment, the
singleton flag, and whether a Hanzi run lies entirely in the shared
table or has yet to see its first unshared cell or has already seen
one. The actual copy determines a valid state path. The verifier can
admit additional paths without weakening the conclusion. At each
transition u → v charge the incoming cell's body and any opening,
plus 12 bits for a declaration change. Apply the singleton deduction
on leaving its state. Let x be the aligned charge and y the paired
charge. Their sums respectively upper-bound Xᵢ and lower-bound Yⱼ.
An opening costs the appropriate count and mode bits, including
the four subset bits for Hanzi.

### 3. Check the price inequality

For either row let aᵢ be 81, 86 or 90, the aligned price of one
ordinary dot and one forced assignment-29 cell at width i. Put

    Z = Bⱼ aᵢ − 26 Aᵢ > 0.

For every allowed transition the verifier checks an integer state
potential P satisfying

    P(v) − P(u) ≤ 2(Aᵢ y − Bⱼ x) − Z (D(u) w(v) + D(v) w(u)).

In the full model this is 3,343 inequalities on 65 states at narrow
original widths, or 3,013 on 57 states otherwise. The proof checks
all nine pairs independently and repeats the checks after excluding
Byte dots. Sum around the period. The left side vanishes. The sum
multiplied by Z is nonnegative by step 1. This proves AᵢYⱼ ≥ BⱼXᵢ.
The argument uses two finite graphs, independent of q and period length.

## Sharpness and the improved cycle

For integer r ≥ 1 take six consecutive groups. Each group repeats
the pair ·x exactly r times, with x successively ⊥, ￥, ＄, ←, ∩, ℃.
Use the Hanzi bytes of [the six-symbol cycle](PULSE.md) throughout,
except for the dots in the last group. Give those dots the Big5
bytes A1 50 and use Byte on 28. The last group's ℃ remains Hanzi
on 28. The first five groups form one Hanzi segment on 30. The C++
output advances one group, so q = 2r.

The expanded optimizer pays aᵢ for each of the first 5r pairs and
respectively 80, 91 or 93 bits per last-group pair. The initial
marker forces a declaration. Each word is the only possible prefix
for its character in this construction. The dot and glyph require
different assignments at every step, including the seam. The
[uniqueness checks](lag_period.py) and the additional test for
A1 50 establish Xᵢ = Aᵢ r.

For the paired plan the first 10r cells cost 130r body bits. Each
final pair costs 16 + 13 body bits plus the Byte and Hanzi headers.
Exactly two declaration changes and the first Hanzi header remain.
Hence

    Yⱼ = Bⱼ r + 24 + HanziHeaderⱼ.

For example at q = 12 the wide price is 1,238 against 3,258 aligned.
The [replay](out/replay-mixed-ratio.txt) checks both decoded rotations
and the aligned price for seven leads through 200. Taking r to
infinity gives the first row. For the native-dot restriction the
[lag-two Hanzi period](LAG_PERIOD.md) attains the second row exactly.

## What fixed ends can change

A bounded head or tail can change the optimum by permitting a
different byte alignment throughout the body. A [replay](rate_ends.py)
illustrates the issue. With € followed by n copies of ŪŽ and bytes
80 followed by n copies of AE DE, the wide price is 40 + 80n.
Each repeated scalar requires a single byte, and the two permissible
assignment sets are disjoint.

Insert ‘ with byte A1 after the marker and append ŽДľ with bytes
AE B4 C4 BE. Both additions admit independent declared spellings.
Now ‘ can take A1 AE. The entire body moves by one byte and can
use DE AE repeatedly under 6. The [controls](out/replay-rate-ends.txt)
find a wide price of 237 + 16n at each tested length. At n = 200
both separate inputs pass both readers. These are different inputs,
so they cannot be compared as an optimization saving. The main proof
only requires an upper bound on the aligned cost with the extra ends.
