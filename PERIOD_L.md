# Exactly two prices at the peak narrow area reduction

The largest [area reduction through base version 9](SHORT_VERSIONS.md)
is **8-L to 3-L**, from 49×49 to 29×29, saving 64.97% before the
quiet zone. Fix both Unicode text and raw payload under the
[paired Model 2 grammars](README.md). Write X for the least strict
price and Y for the unpadded price of an expanded plan. Sum length
minus one over its Byte-mode scalars to get t.

For a strict version-8 minimum, **every expanded plan fitting 3-L**
has t=1 and exactly one of these prices. Each row attains its strict
maximum with an expanded plan that is itself optimal for that input.

| Expanded price Y | Largest possible strict X | Saving |
|---:|---:|---:|
| [433](out/period-l/433-1-expanded.png) | [1,272](out/period-l/433-1-strict.png) | 839 |
| [438](out/period-l/438-1-expanded.png) | [1,256](out/period-l/438-1-strict.png) | 818 |

The second example uses assignment 26 for ط, shared Hanzi for ·‘,
assignment 6 for ĪˇŪĻˇŽĶ and assignment 22 for the rest. It was
found by tracing a 438-bit terminal of score 496 and verifying its
text and bytes independently. These are synthetic examples.
Historical priority is unverified.

## A sharp bound for arbitrary lengths

Use version 1–9 count widths with count overflow relaxed and assume
a strict spelling exists. Fix any integer ceiling C ≥ 393 on Y and
write n = floor((C−113)/8). Both columns are simultaneous maxima
over the indicated group of plans.

| Byte count condition | q | Maximum X | Maximum X−Y | Example X at C=440 |
|---|---:|---:|---:|---:|
| t=1 | 1 | 32n−8 | 24n−121 | [1,272](out/period-l/433-1-strict.png) |
| t=2 | 2 | 32n−32 | 24n−145 | [1,248](out/period-l/433-2-strict.png) |
| t=0 or t ≥ 3 | 3 | 32n−56 | 24n−169 | [1,224](out/period-l/433-3-strict.png) |

Equivalently, for X > 1136−24q the bound on X gives

    Y ≥ 8 ceil((X−16+24q)/32) + 113.

Indeed even C=393 cannot accommodate that X. The next full step
required by X is therefore covered by the theorem.

The third row is attained at t=3. It does not assert attainability
separately at every count in that group.
The [next refinement](PERIOD_FOUR.md) treats t ≥ 4. Each example has Y=8n+113.
The unbounded statement is mathematical. A physical encoding past
version 9 requires repricing at its own widths.

## Proof of the bound

The two targets are A=32n+16−24q and D=24n−97−24q.
A [copyable](V1.md) expanded plan has X ≤ 8Y/5 and X−Y ≤ 3Y/5.
Those bounds suffice at n=35 and increase more slowly than the
targets. An [implicit incompatible plan](V10_LOWER.md) satisfies
4Y−X ≥ 720, also sufficient.

In a declared incompatible plan retain a positive interval about
the exceptional dot on assignment 30. Allocate the [strict Byte
cover](BOUND224.md) G with a 24-bit opening per greedy run inside
the interval and per non-ASCII scalar outside. The entire cover is
a multiple of eight with G ≥ X. If either target fails, G ≥ A+8
or G−Y ≥ D+1. Since Y ≤ 8n+120, either implies

    4Y−G ≤ 456+24q ≤ 528.

Apply the [folded search](STAIRCASE.md) at ordinary score through
528. Track the retained count k in the state. Its only extra limit
is the trivial 528/24=22 since every extra Byte byte adds 24 score.
For retained price p and cover allocation u use the normalized score

    f = 4p−u−24k.

The ordinary score 4p−u is nondecreasing. At a common state including
k the smaller ordinary score also minimizes f. Keep p exactly below
369 and retain only its residue modulo eight above that threshold.
All later tests on those high-price states use only the residue,
score and count.

The run visits 2,849,308 forward and 5,874,923 reverse states.
All 94 terminal summaries are forward with aligned Byte endpoints
and 1 ≤ k ≤ 3. Thus t=0 is impossible in a violation. The following
are all summaries with f ≤ 456.

| k | f | p modulo 8 | Price restriction | Summaries |
|---:|---:|---:|---|---:|
| 1 | 436 | 1 | — | 2 |
| 2 | 436 | 1 | — | 1 |
| 1 | 448 | 6 | p ≤ 342 | 9 |
| 2 | 448 | 6 | p ≤ 358 | 10 |
| 3 | 448 | 6 | p ≤ 278 | 2 |

As in [the M proof](PERIOD_M.md), omitted words contribute
nonnegatively after normalization. Thus

    f + 24t ≤ 4Y−G ≤ 456+24q.

Since t ≥ q and f ≥ 436 this forces t=q. At most 20 score units
remain. An omitted opening would cost at least 48 and any ASCII
Byte would cost 24. The aligned Byte endpoints force any omitted
non-Byte segment to pay its own header. Only non-ASCII Byte words
can be missing, so Y ≡ p modulo eight.

**Residue one.** We have Y ≤ 8n+113. Subtracting 436+24q from
four times this price gives A. Subtracting it from three times this
price gives D.

**Residue six.** Let j=q−k be the omitted extra count. Without
another header, omitted words extend the first or last assignment.
The first can only be 26, 28 or 29 by the positive starts. Each
of its high words carries at least one extra byte. On the final
assignment two or more exterior words would save at least 24 score
units. Indeed, the endpoint aligns and all these words copy into a
single strict Byte run. The new cover is still a multiple of eight
and at least X, so it must satisfy the same necessary score ceiling.
This contradicts the remaining allowance. The UTF-8 boundary rule
of [the cover proof](BOUND224.md) is preserved, as the first retained
word grows the queue and cannot be U+FEFF.

At most j+1 words are therefore missing, at most 2j+1 bytes.
Each of the last three rows gives Y ≤ p+8(2j+1) ≤ 350+16(q−1).
Subtracting 448+24q from four or three times this last upper bound
gives at most A or D already at n=35. This excludes both violations.

## Attaining all three steps

Use [cycle](cases.py) with the following optional UTF-8 prefix.
Prepend its exact bytes to the payload. In each case extend the
existing first assignment-26 Byte segment in the expanded plan.

| q | Prefix | Prefix bytes | Cycle argument |
|---:|---|---|---:|
| 1 | none | — | n |
| 2 | U+07FF | DF BF | n−2 |
| 3 | U+2603 | E2 98 83 | n−3 |

The [cycle induction](STAIRCASE.md) gives strict price 32m−8 and
expanded minimum 8m+113 at every argument m ≥ 32. Each prefix has
only its UTF-8 spelling. A strict plan cannot use implicit UTF-8
because consuming D8 B7 for ط would expose A1 A4, which cannot
start any strict spelling of ·. The forced declaration 26 must
therefore end before ط, which uses D8 on assignment 24. Deleting
the prefix removes its full declaration, header and body. Conversely,
the cycle's strict spelling can follow that declared prefix. Hence
the prefix adds exactly 24 plus eight times its byte length to X.

In the expanded plan it adds only the body cost. A cheaper plan
cannot be copyable or implicit by the bounds above. Removing the
declared prefix from such a plan would save at least its body cost
and leave a cheaper spelling of the original cycle. The new first
scalar is ط, so this deletion exposes no UTF-8 BOM. These prices
give equality in both columns at every step.

## The two physical prices

Capacities at L are 1,248 for version 7, 1,552 for version 8,
272 for version 2 and 440 for version 3. At C=440 only t=1 can
exceed 1,248. At C=432 even that count cannot. Thus 433 ≤ Y ≤ 440.
Now G ≥ 1,256 requires ordinary score at most 504. The same search
shows all k=1 summaries within this score have ordinary score at
least 460 and residue 1 or 6. Less than 48 remains, so Y has that
same residue. This leaves 433 and 438.

At Y=438 the ordinary score ceiling falls to 496. Any retained
score below 496 at residue 6 is 472 with p ≤ 342. At least 12
additional bytes are needed. Since t=k=1, each is a singleton
and at most one can be ASCII. All high singletons must be in the
aligned suffix. Copying at least eleven into one strict opening
saves at least 240 bits, contradicting G ≥ 1,256 for that revised
cover. Thus X ≤ 4·438−496=1,256.

## One bit past the capacity

For X ≥ 1,249 the inverse inequality forces at least 441 bits when
t differs from one. Prepending U+07FF to cycle(39) achieves
[441 bits](out/period-l/441-2-expanded.png) at t=2 and X=1,280.
Prepending U+2603 to cycle(38) gives [441 bits](out/period-l/441-3-expanded.png)
at t=3 and X=1,256. Both expanded optima require version 4-L by
a single bit. The second has the same strict price as the 438-bit
example, on a different input.

Run `python3 period_l.py` after [setup](README.md) and the linked
prerequisites. The [replay](out/replay-period-l.txt) regenerates
the tables, checks the induction and folded proof, and decodes
all twelve symbols with both readers. Independent [packing](cuts.py)
bounds certify both optima for each input. The [projection](PROJECTION.md)
also certifies each expanded price.
