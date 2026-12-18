# Isolating the final wide-to-middle QR shifts

This intermediate check uses the earlier cutoff of 7,301. The
[stronger certificate](NATIVE_FLAG.md) later resolves all 17 rows.

For the [declared two-reader comparison](NATIVE_CUT_FOUR.md) on 13,977
eligible cells, the 39-M to 26-M interval narrows to **8,205–8,206 bits**.
This follows from the existing unrestricted shift coverage and the
[overhead certificate](NATIVE_TRANSFER.md). It leaves the number of
unresolved ordinary bit prices at 17. The upper ends are attained.
Counts surviving the tests below need not correspond to a decodable walk.

## One shift, no outside cells

Use [the same notation](NATIVE_TRANSFER.md). Keep Unicode text, raw
C++ bytes, correction level and required declarations fixed. Price the
aligned input at wide widths X and middle widths X − 2r. Price its
competitor at middle widths Y and wide widths Y + 2s. Each price uses
the corresponding QR Model 2 headers before termination and padding.
At most 45 aligned bits per cell rule out narrow destinations by the
payload alone in every row tested.

An improvement over the [price table](out/native-cut/prices.csv) needs
a shift leaving lead three. Existing unrestricted checks require that
shift to satisfy all three inequalities

    D = 5Y − 2X ≥ 7,301
    A = 43Y − 18(X − 2r) ≥ 63,663
    E = 27(Y + 2s) − 11X ≥ 42,113.

For a full improvement, [transfer](NATIVE_TRANSFER.md) gives A ≤ 64,217
on the ordinary rows and A ≤ 64,555 on the extra exact-overflow row.
Competing declarations cannot merge at either end of a shift. Separate
aligned prices can only overestimate X − 2r. Thus A on the whole input
is at least the sum of the contributions of its pieces. Any other shift
contributes [at least 62,129](NATIVE_BANDS.md), and any aligned interval
contributes at least 25 × 39 = 975. Even 64,555 < 63,663 + 975. Hence
the expensive shift must occupy the entire input.

Both endpoints are Hanzi. In particular the [shift overhead](NATIVE_TRANSFER.md)
satisfies

    T = Y + 8X − 373r − 30 ≥ 1,355.

This replaces the weaker allowance of 18 in the whole-plan test. For
39-M take X ≥ 16,817 and Y = 8,204. Parity gives even X. At X = 16,818
the previous test permits r ≤ 379 and A forces r ≥ 379. Increasing X
by two drops the A ceiling by 36, since r cannot yet increase.
Thereafter the ceiling never increases. At X = 16,818 and r = 379,
the isolated T is just 1,351, which rules out this price.

## Checking all count combinations

Let n count cells, r aligned segments, k aligned Kanji segments, s
competing segments, j competing Kanji segments and e competing ECI
runs. Use the [canonical pricing](NATIVE_RESIDUE.md) at these widths.
The final 比亥 pair forces a Kanji-to-Hanzi switch within assignment 26.
There are [at least 31 ECI runs](NATIVE_RUN_FLOOR.md). Put a = n − r,
u = j − k and h = s − e. The endpoints imply exactly 2k mode switches.
Unchanged assignments at segment boundaries must be mode switches.
An extra Kanji split lies at a boundary merged by the aligned plan.
This gives

    1 ≤ k,   2k + 1 ≤ r,   2k + 1 ≤ s ≤ n
    1 ≤ h ≤ min(2k, s − 31),   0 ≤ u ≤ min(a, s − 2k − 1)
    X = 45r + 13a − 4k
    Y = 13n + 30s − 4k − 4u − 12h.

For each exact budget Y below the existing example, try all X of
matching parity from the preceding capacity plus one through the D
ceiling. The extra row fixes X to 22,497. The A and T tests bound r.
At fixed r, X determines a modulo four. For the upper bound use

    Y + 8X = 373r + 117a + 18 + 14u + 18(s − 2k − 1 − u) + 12e.

Try all such a, recovering k. The E threshold and the bounds on u and h
restrict s. For each s the equation fixes g = u + 3h. Take the largest
allowed h no greater than floor(g/3). This minimizes nonnegative u,
so a failure of its upper bound rejects all smaller h too. Each of D,
A, E and the optional score B below is independent of that choice.

## Optional coverage by length and savings

A separate coverage certificate for every shift with

    B = 25n + Y − X + 2r < C

would require B ≥ C on this same isolated improvement. With C = 2,074
the test would resolve 13 of the 17 ordinary rows. The four remaining
intervals would have the following sufficient strict A thresholds.
A proof for every shift with A below the corresponding threshold
would settle that interval.

| Start | Floor with C = 2,074 | Attained | Sufficient A threshold |
|---|---:|---:|---:|
| 28-L | 6,181 | 6,182 | 63,698 |
| 31-L | 7,035 | 7,040 | 63,872 |
| 28-M | 5,094 | 5,097 | 63,753 |
| 36-M | 7,282 | 7,290 | 64,002 |

The separate exact overflow comparison at 40-L would narrow to
10,479–10,497 and require A below 64,412. These conditional statements
are arithmetic implications only. The count check never certifies
new shift coverage.

## Replay

From the lab root with the [pinned dependencies](CORE_ORDER.md#replay),
run

    PYTHONPATH=.deps:. python3 -B native_transfer_counts.py
    PYTHONPATH=.deps:. python3 -B native_transfer_counts.py --gain 2074
    PYTHONPATH=.deps:. python3 -B test_native_transfer_counts.py

The first two commands print the old and new floors and sufficient
strict thresholds for each score separately. A zero threshold means
the aggregate test already settles the row. The test independently
loops through k and recovers n from the wide price. It solves the
middle price using the least feasible e, checking all 80,277 projected
count tuples across the 17 ordinary rows and the extra comparison.
