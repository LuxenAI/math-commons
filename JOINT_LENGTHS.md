# Exact Model 2 price with both lengths fixed

Consider declared [paired plans](PAIRED.md) that end at least
one corresponding Unicode scalar at different byte offsets in
the two readers. Use the same clean alphabet without U+FEFF or
U+FFFD, assignments, headers and raw-byte requirement as in the
[queue proof](QUEUE_MEET.md). Both readers must give the required
text and correction level. C++ must also recover every prescribed
byte. Count supplementary characters as one scalar each.

The minimum unpadded price over all inputs with **m Unicode scalars
and n bytes** has a constant-time formula. It is a lower bound on
the price of using differing boundaries on a specific input.
Aligned encodings may cost less. This result concerns these two
pinned readers. Historical priority is unverified.

One consequence is a hole in the possible lengths at 10-Q, which
has 1,232 bits. All three examples have 37 scalars. Each row uses a
different input, and its QR was read by both readers.

| Raw bytes | Minimum at middle widths | Fits 10-Q | Example |
|---:|---:|:---:|---|
| 69 | 1,223 | Yes | [10-Q](out/joint-lengths/37-69-10-Q.png) |
| 70 | 1,236 | No | [11-Q](out/joint-lengths/37-70-11-Q.png) |
| 71 | 1,232 | Yes | [10-Q](out/joint-lengths/37-71-10-Q.png) |

The 70-byte optimum extends a Shift JIS segment by three two-byte
words and pays for one Numeric digit. The 71-byte optimum extends
it by four words. The extra 16-bit word displaces a 20-bit Numeric
segment.

## Formula

Write K = n − m, t = m − 33 and d = K − 30. By the [length
inequalities](SPREAD.md), the domain is 0 ≤ d ≤ 3t. Outside it
the price is infinite. Otherwise use the following constants.

| Versions | Seed A | Kanji L | Byte B | Numeric h |
|---|---:|---:|---:|---:|
| 1–9 | 1,094 | 12 | 12 | 14 |
| 10–26 | 1,168 | 14 | 20 | 16 |
| 27–40 | 1,218 | 16 | 20 | 18 |

Set C(x) = min(16x, L + 13x). Let N(0) = 0 and
N(z) = h + ceil(10z/3) for z > 0. Set

    x = min(d, floor((3t − d)/2)),     q = ceil(d/3).

Start with A and add the cheaper available extension.

| Extension | Price |
|---|---:|
| Maximum copies, x = d | C(x) + N(t − x) |
| Maximum copies, x < d | C(x) + B + 8(d + t − 2x) |
| No copies, d > 0 | B + 8(d + q) + N(t − q) |

There are exactly **two exceptions**, both in versions 10–26.

| Scalars | Bytes | Table price with A | Exact price | Verified example |
|---:|---:|---:|---:|---|
| 39 | 77 | 1,299 | **1,294** | [10-L](out/joint-lengths/39-77-10-L.png) |
| 40 | 79 | 1,312 | **1,310** | [10-L](out/joint-lengths/40-79-10-L.png) |

Compare the result with capacity. The [implementation](length_bound.py)
returns the price and the minimizing extension. The
[constructor](joint_lengths.py) generates actual text, bytes and
segments at the requested lengths.

## Why the extensions suffice

In the [33-scalar seed](boundary_example.py), assignment 20 has
just read a single A1 in Byte mode and the pending scalar is 癸.
Insert x copies of E1 A1 at that point. Both readers process the
additional 癸 scalars, with the same character still pending at the
end. Either extend Byte at 16 bits per copy or open one Kanji run
on that assignment at L + 13x. This costs C(x).

After the terminal triple, assignment 26 is already active. Append
y UTF-8 Byte scalars with total length y + d − x, and z digits in
Numeric mode. The conditions are

    x + y + z = t,     0 ≤ d − x ≤ 3y.

Use four-byte 𠀀, three-byte 漢, two-byte π and one-byte 0 as needed.
Their added price is C(x) + N(z), plus B + 8(y + d − x) when y > 0.
The two exceptional inputs use a different interval with 38 native
cells and either one or two Byte scalars. The checker independently
walks each label, emits the stream, checks its length and scans it.
For feasible versions count fields suffice, since the smallest body
overflow in each mode already exceeds that band's largest capacity.

First minimize over all such extensions. If y = 0 then x = d.
If y > 0 and z = 0, increasing x saves 16 per copy in Byte and
costs at most 16 in C. Take the largest feasible x. If this
reaches d with remaining single-byte characters, Numeric costs
at most B + 8(t − d).

For y,z > 0 and fixed x, reduce y to ceil((d − x)/3), moving spare
characters to Numeric. Each move saves at least four bits. To see
why x = 0 then suffices, measure the added cost in units of

    V = 9Y − 86K − 30m.

Above the seed, a UTF-8 run at its minimum character count contributes
9B plus 0, 28 or 14 according to its excess modulo three.
The Numeric run contributes 9h plus 0, 6 or 3. Thus zero copies
cost at most 9(B + h) + 34 in these units, also when a run vanishes.
Two or more copies add at least min(28x, 9L + x) ≥ 56, so cannot
improve this case. A single copy adds 28. It can compete only if
d − 1 is divisible by three. Then removing the copy increases the
minimum UTF-8 scalar count by one and leaves the digit count fixed,
for the same total price. This proves the table for the extensions.

## Lower bound for all other plans

The contributions to V are particularly simple.

| Body | Contribution per JS scalar |
|---|---:|
| Native Hanzi or Kanji | 1 |
| Byte with l bytes | 14(4 − l) |
| Numeric or Alphanumeric | At least zero in aggregate |

All declarations and headers are multiplied by nine. The seed
has V₀ = 9A − 86·30 − 30·33. The extension with no copies
shows that a competitor only matters through

    V₀ + 9(B + h) + 34.

Choose the first interval between joint alignments containing a
different boundary. Include its initial declaration, even when paid
earlier. As in the [difference proof](SPREAD.md), neither endpoint
can share a data segment with exterior words. The projected charge
of any whole exterior is nonnegative.

### Two or more completed characters ahead

Use the [bidirectional checker](multi_lead.cpp) with the same
audited ordered queues and crossing-edge argument as in
[the difference proof](SPREAD.md). A retained shifted Byte word
is on 20 with one or two bytes. Packed moves cost zero. Charge
a synthetic rotation zero on a packable character and 14 otherwise.
Every such character is in the BMP and any aligned Byte spelling
uses at most three bytes. Keep native identities. Scale the
opening-dominance inequalities by nine. The full restart charge H
is nine times the largest opening with one declaration.

| Width | Forward F | Reverse R | H | V₀ | F + R + 2 − H |
|---|---:|---:|---:|---:|---:|
| Narrow | 3,100 | 3,694 | 252 | 6,276 | 6,544 |
| Middle | 3,490 | 4,096 | 288 | 6,942 | 7,300 |
| Wide | 3,710 | 4,344 | 288 | 7,392 | 7,768 |

Every total ≤ F + R + 1 − H yields a contact, either directly or
after one extra forward transition. No flagged contact occurs.
The last column therefore excludes any strict improvement, including
paths of arbitrarily large lead.

### One completed character ahead

Reuse the [one-lead search](spread.py) with the new additive charge.
For every state keep assignment, mode, unfinished C++ prefix and
pending character. Compute forward and reverse minimum charges
and retain all paths able to finish within the ceiling. In this
interval packed words are impossible and every edge costs at least
one. Keep the minimum V at each state and length pair. No future
transition depends on how that pair was reached. The end tables are

| Width | States | States with lengths | Final length pairs |
|---|---:|---:|---:|
| Narrow | 7,156 | 8,062 | [272](out/joint-lengths-0.csv) |
| Middle | 7,356 | 13,557 | [351](out/joint-lengths-1.csv) |
| Wide | 7,320 | 13,850 | [365](out/joint-lengths-2.csv) |

For every row the checker compares the exact standalone interval
price to the formula. The two exceptions have V − V₀ of 266 and
294. Even one exterior segment costs at least 126 in these units,
taking either above the middle ceiling of 358 above V₀.

### Exterior words

In any other row replace the interval by the extension at its
lengths. The replacement is for a lower bound over lengths. Its
text can differ from the original. Each exterior native segment
of length r pays at least L + 13r, enough for r additional copies.
Each Byte segment pays for a UTF-8 run of its own byte and scalar
counts since each word uses one to four bytes. Any packed segment
pays for Numeric at its length, since the Alphanumeric body covers
the one-bit header difference on the first character.

Combine these contributions. Copy costs are subadditive since
C(x) = 13x + min(3x,L). Byte runs can merge and rounded Numeric
costs are subadditive. Thus the combined extension costs no more
than the original plan. The formula minimizes over those extensions
and can only improve in its two exceptional cases. This completes
the lower bound at every length pair.

## Replay

After [setup](README.md), run the following with assertions enabled.

```sh
export PYTHONPATH=.deps:.
python3 -B -u joint_lengths.py
python3 -B -u verify_lengths.py
python3 -B -u length_pairs.py
```

See the [interval replay](out/replay-joint-lengths.txt), the
[optimizer checks](out/replay-verify-lengths.txt) and
[all-capacity tests](LENGTH_PAIRS.md).

## Skipping the second optimizer safely

[paired.first](paired.py) first finds the expanded solution in a
count band. A declared plan with identical scalar boundaries can
be copied at no greater cost. For Byte the same reversible spelling
is available. The [audit](verify_lengths.py) exhausts all native
labels at each declared assignment in the C++ converter. It finds
7,104 aligned Hanzi choices on 29, 114 on 30 and 6,872 Kanji on
20. All 14,090 are present on exactly those assignments in the
expanded optimizer. Packed words are neutral. A declaration used
only on them may be delayed to the first word that needs it or
deleted if none do. The leading ASCII-only undeclared part is
available as Latin-1.

A different-boundary plan must start its first excursion with
”± at the corresponding position in the text and A1 B1 at
the corresponding position in the payload. It ends with 豈比亥
or 姣比亥 and E6 AF 94 E4 BA A5. By the minimum interval lengths
these two starts must be separated by at least 30 scalars and
57 bytes respectively. Looking at the earliest possible opening
and latest possible ending loses no candidate.

Consequently the second search can be skipped when those offsets
are impossible, the length pair is impossible, the price bound
exceeds the largest capacity in the band, or the bound already
meets the expanded optimum. The expanded plan already wins ties.
U+FEFF bypasses this optimization. U+FFFD is outside the original
declared search. Both reader checks remain compulsory on emitted
images.

The regression compares 130 test inputs at three count widths
and four correction levels. It includes the **91** choices for
which a cheaper declared path fits, plus ties, impossible data
and capacity misses. In these 1,560 hypothetical calls, length
alone excludes 720, price excludes 423 more and endpoints another
287. The remaining 130 contain every cheaper fitting solution.
These are decision counts on the stated inputs. They do not
predict timing on other messages or measure production traffic.
