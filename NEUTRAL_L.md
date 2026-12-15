# A version 4-L candidate cannot use Numeric or Alphanumeric mode

Under the [fixed-payload comparison](README.md), take an input whose
base minimum is version 10-L. If an expanded plan fits in 640 bits,
it cannot use either neutral mode. This lemma applies through the
full version 4-L capacity. It does not exclude all-Byte and native
combinations on its own.

Use [the pressure proof](PRESSURE.md) and the definitions in
[NARROW_L.md](NARROW_L.md). The copyable and implicit branches already
exceed 640 bits. For a declared incompatible plan the available slack
above 5,642 is at most

    50 × 640 − 11 × 1864 − 6 × 852 − 5642 = 742.

A neutral segment with a characters, H header bits and P data bits
contributes 50(H+P)−166a beyond the retained search. This is at least
650. Other ASCII bytes cost 234 apiece. So there is exactly one such
segment if there is any, and it contains all the ASCII. No other
header can be missing. We still need J ≥ 76 in other headers and
declarations, with J divisible by four.

For n non-ASCII Byte bytes the integer constraints now read

    Y = J + H + P + 13h + 8n
    G = 8(n+2h+a) + 24(n−t+h−u) ≥ 1857
    p = 8(n+2h) + 15(h+t−d) + 13a ≥ 852
    50Y − 11G − 6p − 50(H+P) + 166a ≥ 5642.

The last expression equals 50J + 24h + 174t + 264u + 90d. This uses
the ordinary upper bound of 13 per ASCII scalar in the two-width
calculation. We enumerate both choices of H and P with exact rounding.
There are 80 profiles, all Numeric at exactly 640 bits. They represent
16 possible run lengths between 1 and 33 digits.

## A tighter bound on digits

The unique ASCII run consists entirely of consecutive digits. If even
one digit is in Byte mode in the middle-width base plan, its contribution
to the estimate of 4X−3Z is at most eight. This reduces p by five.
No changes to guessed byte segments are needed.

Otherwise all digits are in neutral mode. At middle widths a Numeric
segment is strictly cheaper than an Alphanumeric segment of digits,
even for one digit. Adjacent Numeric pieces can always merge. Thus
the minimizing base plan uses one Numeric segment for all a digits.

It contributes at most ceil(10a/3)+8, since 4×14−3×16 = 8. This is at
most 8a+4 for every positive a. In both cases the price estimate drops
by at least min(5,5a−4). We use this improvement only on the final
comparison and leave the pressure calculation unchanged.

The largest value of p−min(5,5a−4) among the 80 profiles is **851**.
The capacities require at least 852. A single digit comes closest,
with p = 852 before the correction. Run `python3 neutral_l.py` to
check all the cases.
