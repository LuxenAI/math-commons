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

The unique ASCII run consists entirely of consecutive digits. In a
minimum middle-width base plan every Alphanumeric segment within it
can be replaced by Numeric. The latter is strictly cheaper even for
one digit. Two separated Numeric pieces could be combined, including
any intervening all-digit Byte data. This saves a header, and any
needed declaration can move to its first non-ASCII use. Thus there is
at most one Numeric segment. The other digits, if any, cost at most
eight apiece in the calculation of 4X−3Z.

For a Numeric segment of length k the contribution to 4X−3Z is at
most ceil(10k/3)+8, since 4×14−3×16 = 8. This is at most 8k+4 for
every positive k. Hence the entire contribution is at most 8a+4.
We only use the tighter price on the final comparison and leave the
pressure calculation unchanged.

The largest value of p−13a+(8a+4) among the 80 profiles is **851**.
The capacities require at least 852. A single digit comes closest,
with p = 852 before the correction. Run `python3 neutral_l.py` to
check all the cases.
