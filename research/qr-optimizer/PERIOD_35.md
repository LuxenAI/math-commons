# The first 46.22% reduction at Q within the periodic price bound

**35 extra bits are necessary and sufficient** for a version 7-Q
to 4-Q reduction in the family below. With that allowance the
expanded symbol requires at least **377 bits**. The
[613-bit strict QR](out/period-35/16-Q-strict.png) and
[377-bit expanded QR](out/period-35/16-Q-expanded.png) meet
the bound, going from 45×45 to 33×33 at Q. At H, the least
price for the same reduction falls from 273 to **270 bits**
when the allowance increases from 27 to 35.

These are synthetic examples. The comparison fixes the Unicode
text, raw payload and correction level within each pair. It uses
the [two Model 2 grammars and readers](README.md). At the count
width of the smallest expanded symbol let X and Y be the minimum
strict and expanded prices before termination and padding. Both
symbols must be encodable. Choose an expanded minimizer containing
an incompatible Hanzi cell, and let t ≥ 1 count its extra Byte
bytes, summing word length minus one per Byte-mode scalar.
Write P(t) for the [periodic minimum](PERIOD.md) and require
Y ≤ P(t)+35. The [unrestricted thresholds](VERSIONS.md) apply
if this condition is dropped. No historical priority is claimed.

## Best grid reductions

Each row gives the greatest possible percentage reduction in
grid area for the expanded count width and level. Among all pairs
attaining that percentage, the expanded price shown is the least
possible. The strict price is for the particular witness. Quiet
zones are excluded.

| Expanded width | Level | t | Extra bits | Bits | Versions | Area saved |
|---|---|---:|---:|---:|---:|---:|
| 1–9 | L | 5 | 24 | 445 → 254 | 4 → 2 | 42.61% |
| 1–9 | M | 1 | 32 | 360 → 214 | 4 → 2 | 42.61% |
| 1–9 | Q | 16 | 35 | 613 → 377 | 7 → 4 | 46.22% |
| 1–9 | H | 6 | 32 | 485 → 270 | 7 → 4 | 46.22% |
| 10–26 | L | 295 | 35 | 3695 → 3379 | 15 → 13 | 19.70% |
| 10–26 | M | 140 | 27 | 2039 → 1723 | 12 → 10 | 23.10% |
| 10–26 | Q | 84 | 35 | 1447 → 1131 | 12 → 10 | 23.10% |
| 10–26 | H | 68 | 27 | 1271 → 955 | 13 → 10 | 31.76% |
| 27–40 | L | 1049 | 35 | 11745 → 11429 | 28 → 27 | 6.11% |
| 27–40 | M | 794 | 35 | 9025 → 8709 | 28 → 27 | 6.11% |
| 27–40 | Q | 554 | 35 | 6465 → 6149 | 28 → 27 | 6.11% |
| 27–40 | H | 444 | 35 | 5289 → 4973 | 29 → 27 | 11.67% |

The earlier best Q reduction within 27 bits was 8 → 5. For that
specific version pair the least price now drops from 481 to 473.
Both readers checked [709 strict bits](out/period-35/25-Q-strict.png)
and [473 expanded bits](out/period-35/25-Q-expanded.png).

## A sharp bound for every count and budget

Fix a width and a budget d from 0 to 35. The maximum price
difference G(t,d) = max(X−Y) subject to Y ≤ P(t)+d in the price
model is the maximum of [the previous formula](PERIOD_BUDGET.md)
at min(d,27) and all applicable entries below. As usual a price
formula can be used without requiring a physical symbol of that
size. The area calculation separately checks capacities.

| Minimum d | t | Narrow | Middle | Wide |
|---:|---|---:|---:|---:|
| 32 | 1 | 146 | 200 | 198 |
| 32 | 2, 3, 4 | 191 | 250 | 252 |
| 32 | 5 or a positive multiple of 3 at least 6 | 215 | 282 | 284 |
| 35 | at least 6 | 236 | 316 | 316 |

Thus a saving of 236 narrow bits with t=6 costs at least
P(6)+35 = 273 bits. At 270 the sharp saving is 215, sufficient
for version 7-H. At t=16, reaching 236 bits saved first becomes
possible at P(16)+35 = 377 bits.

## Proof by retained intervals

The [charged prefix bound](PERIOD_PHASE.md) and
[inverse traversal](PERIOD.md) supply the following path counts.
The direct check of the first possible ASCII rotation runs in
both directions. The independent implicit checks cover all three
score ceilings. Reprice middle paths at wide counts by adding two
bits of excess per native run beyond the first.

| Width | Reverse | Cross 13 | Cross 16 | Cross 20 | Aligned Byte | Aligned Hanzi |
|---|---:|---:|---:|---:|---:|---:|
| Narrow | 110 | 5262 | 376 | 114 | 8414 | 10 |
| Middle | 11 | 910 | 88 | 21 | 2485 | 8 |
| Wide | 11 | 910 | 88 | 21 | 2480 | 0 |

Write k for retained extra Byte bytes, y for retained expanded
price and δ = y−P(k). The [replay](period_35.py) checks the
word equation on each forward path. Every path starts aligned
with D8 against D8 B7. Reverse paths start with a deficit on
UTF-8 at δ ≥ 19. No earlier UTF-8 word can create that deficit
and changing assignment costs too much.

**Crossings.** To leave the positive interval with a strict
surplus byte requires the next expanded word to start with that
byte. On 16 the pending byte is 83 or 97, and δ ≥ 19. On 13 it
is 98. Neither singleton page can catch up using singleton words.
A new page can fit only on a narrow 13 exit at δ = 3 or 11.
The remaining budget is at most 32 bits. A new declared native
group costs at least 37 including its first cell. The only Byte
pages accepting 98 are 23 and 24 with singleton words, and 20
with two-byte words. After a declared opening no further opening
fits. On 20 the second byte of the expanded pair must start
the strict spelling. Of 145 pairs only two match that test.

| Expanded | Strict | New pending byte |
|---|---|---|
| 98 A8 | A8 C4 | C4 |
| 98 D1 | D1 F0 | F0 |

F0 cannot begin a Shift JIS word here. C4 can only repeat the
deficit or require EF next, equally impossible. For a crossing
already on 20 the pending BD likewise repeats or requires EF,
as in the [previous proof](PERIOD_BUDGET.md). There δ ≥ 19
leaves too little for a new assignment or a Kanji header and cell.

**Aligned exits.** Price each strict interval at x using whole
segments. The first strict word requires 24 and the last requires
26. Copy the exterior, allowing the two boundary costs in the
[reconstruction argument](PERIOD_BUDGET.md). An additional shared
Hanzi run needs at least 28+13 bits. On 29 a Byte ending has
δ ≥ 11, leaving less than the 16+13 bits needed to start Hanzi
on that assignment. A Hanzi ending has δ ≥ 32, so neither an
extra cell nor a new mode fits. Low-only continuations can use
the strict endpoint assignments.

Put T(i) = 3P(i)−32i and R(j) = [0,16,8][j mod 3]. Let h be 24
at narrow counts and 32 otherwise. Let v indicate an extra strict
opening to restore the expanded terminal page for a high word.
Forbid v on a native ending, and on 29 if t=k. Then

    d ≥ δ + (T(k)+R(t−k)−T(t))/3 + 8v [final page ≠ 29]
    X−Y ≤ x−y + h ([t > k] + v).

Maximizing x−y within each class (k,δ,ends on 29,mode) leaves
98, 81 and 76 classes. All have k ≤ 14. The replay verifies
the displayed formula for all 36 budgets at t=1,…,17. Above 14,
the inequalities and formula both repeat every three.

**Attainment.** For d=32 at t=1,2 append Cyrillic В with byte C2
to the previous 24-bit witness. At t=3 use the double-dot string
in `witness`. Prepend a forced UTF-8 snowman to the earlier t=2
example for t=4 or the new t=3 one for t=5. For larger multiples
of three prepend forced U+1F600 words to t=3. For d=35 start with
the earlier 27-bit t=5 witness. Write t−5 = 3q+r. Prepend q
copies of U+1F600 followed by nothing, U+07FF or U+2603 according
to r. For a wide example whose winning excess is already 27,
appending another В adds eight bits to both prices.

The tests compare 311 distinct winning choices through t=18
by word factorization and a separate optimizer. Each repeated
four-byte prefix word adds 32 bits on both sides and shares its
UTF-8 opening. This proves attainment for all counts by repetition.

## From prices to versions

For each capacity C bound X by maximizing P(t)+d+G(t,d) at
d = min(35,C−P(t)). The [count-width estimates](PERIOD_BUDGET.md)
cover cases where the strict plan needs wider counts. Compare
the ratios of grid sides by cross multiplication. At every level
and width only the displayed expanded version can attain the best
ratio. Run the bound again one bit below each proposed Y.

Two narrow exceptions need a residue check. At Y=253, reaching
441 strict bits requires k=4 or 5, δ=19 and v=0. At Y=269,
reaching 481 requires δ=19 and either k=4 with v=1 or k=5 with
v=0. In all four cases at most four excess bits remain above
the required exterior cost. No further header or native cell
fits. Only Byte bodies remain, so Y−P(t) must be 19 modulo eight.
Neither 23 nor 31 qualifies. This reduces each upper bound by one.

For Q with expanded version 4 and budget 34, the strict upper
bound is 596, below the version 6 capacity of 608. With budget 35
but Y ≤ 376 the upper bound is 605. The 613-bit witness fits
version 7 and proves both thresholds. For Q with Y ≤ 472 the
bound is 701, within version 7's 704 bits.

## Reproduction

After [setup](README.md) run `python3 period_phase.py` and
`python3 period_35.py`. Add `--rebuild` to the first command to
regenerate the inverse lists. The [phase replay](out/replay-period-phase.txt)
and [price replay](out/replay-period-35.txt) record the checks.
The PNGs under `out/period-35` are verified by both readers.
