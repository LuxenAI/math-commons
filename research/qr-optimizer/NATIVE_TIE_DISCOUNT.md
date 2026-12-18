# A length-sensitive cut for the 13-L price tie

Work in the [same declared native comparison](NATIVE_TIES.md) with
one QR Model 2 symbol. Both plans preserve text, raw C++ bytes and
correction level for each input. The aligned reader pair agrees at
every cell and the competitor agrees at the end.

## Why a missing tie needs 113 to 133 cells

Suppose there is a missing input costing M = 2,721 bits at the
minimum 12-L destination. Its aligned middle price P must exceed
12-L capacity, so P ≥ 2,961. It must have a shift reaching completed
lead four or more. Otherwise the lead-three proof already includes
that input. A shift exceeding this cap satisfies

    43M − 18P ≥ 63,663
    5M − 2(P + 2r) ≥ 7,482
    27(M + 2s) − 11(P + 2r) ≥ 42,113

by the [three unrestricted cuts](NATIVE_FLAG.md). Here r and s
are its aligned and competing segment counts. The first expression
is superadditive at shift boundaries. Another shift contributes at
least 62,129. An exterior aligned interval contributes at least
25 × 39 = 975. Yet 43 × 2,721 − 18 × 2,961 = 63,705, so the missing
tie must be a single shift occupying the whole input.

The two prices have equal parity. This leaves P in {2,961, 2,963}.
As in the [count proof](NATIVE_FRONTIER_COUNTS.md), use n cells,
k aligned Kanji runs, j competing Kanji segments and e declarations.
Both endpoints are Hanzi. Consequently

    P = 13n + 30r − 4k          M = 13n + 18s − 4j + 12e
    67 ≤ n ≤ floor((M − 828)/13),    1 ≤ k,    2k + 1 ≤ r ≤ n
    max(32,2k + 1) ≤ s ≤ n,    k ≤ j ≤ min(k + n − r,s − k − 1)
    e ≥ 31,    1 ≤ s − e ≤ 2k.

Testing these necessary conditions leaves only 113 ≤ n ≤ 133.
There is also a direct proof of the lower end. The second cut gives

    r ≤ floor((5 × 2,721 − 2 × 2,961 − 7,482)/4) = 50.

Then 2,961 ≤ P ≤ 13n + 30 × 50 − 4 gives n ≥ 113. Only this
direction is needed for the discounted score.

## Charging fewer bits on aligned merges

Calculate the score

    C = 4,148n + 840(M − 13n) − 278(P − 13n)
      = 840M − 278P − 3,158n.

This is at most 1,105,628 for the missing tie. The maximum occurs
at n = 113 and P = 2,961. The [twelve-cell cycle](NATIVE_DOT.md)
has C = 96 per turn. Unlike a test of 43M − 18P alone, this score
uses the lower bound on length to reduce the required threshold.
A cut at 1,317 × 840 = 1,106,280 suffices.

Use the [same integer verifier](NATIVE_GAIN.md) on the full
occurrence-trimmed relation. A cell costs 4,148 plus 840 times its
new competing header and declaration cost, minus 278 times its new
aligned header and declaration cost. For a join use the usual middle
rebate scaled by these two multipliers. The length term is additive
and cancels from every join rebate.

The [first certificate](native_tie_discount.txt) supplies all
integer scalar, prefix and label potentials. The [driver](native_tie_discount.py)
checks both directions of every retained rule and all 3,192 join
rebates. The [moving split](native_tie_bias.txt) uses the same flag
indices as the previous proofs, divisor 1,000,000 and clip 255 × 840.
After checking the reverse inequalities it invokes the existing
C++ checker with a history bit recording whether any completed lead
has exceeded three. Every disallowed overlap aborts the run. There
is no completed lead cap in the search.

To find the weights, start from the middle certificate divided by
6,364. Formally replace the price of a merged cell by p and a new
aligned header of h bits by −(p + 5)h/30. At p = 325/43 the score is
the previous 43M − 18P divided by 43. Decrease p under the forward
inequalities using five passes with potential changes limited to
two units per pass. Scale by 840, round p upward and add five units
to cover rounding. Round the aligned multiplier down. Normalize the
opener to zero. For the split, find a correction to the previous
combined potentials with minimum sum of absolute changes under the
new reverse inequalities. Shrink the split by 0.99999 and round.
Only the final integer checks enter the proof.

The [full run](out/replay-native-tie-discount.txt) visits 129,637,089
forward and 137,106,421 reverse labels. No long crossing fingerprint
matches. The one short comparison costs 1,140,844, exceeding the
1,106,280 threshold. This excludes every possible extra winner at
13-L and completes the unrestricted count for all 102 reductions.
Historical priority is unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The two
[tests](test_native_tie_discount.py) check the arithmetic and compare
1,296 four-cell label strings against exhaustive assignment choices
at all five cuts. The second command tests a smaller threshold.
Only the third command reaches 1,317 units.

    PYTHONPATH=.deps:. python3 -B -m unittest test_native_tie_discount
    PYTHONPATH=.deps:. python3 -B native_tie_discount.py 405 560
    PYTHONPATH=.deps:. python3 -B native_tie_discount.py 537 780
