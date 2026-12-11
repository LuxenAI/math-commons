# Order-four deficient color symmetry for minimum-weight quotients at 53

The [weight-13 census](binary-unitary-53-census.md) gives seven binary supports up to affine changes of sites and a global phase. Here the quotient is \(Y/X\) in the characteristic-two cyclic ring. **At period 53, a pair with a quotient of weight 13 cannot have order-four affine symmetry of the 17-site deficient color set in either row.** The new completion tests the six classes with trivial dilation stabilizer and reproduces the remaining class. This extends the [quartic-subgroup case](binary-unitary-quartic-completion53.md).

## Normalization and inventory

Remove the translation and phase of the quotient by changing the second row, then apply a common dilation to put the binary support \(S\) in its recorded coordinates. Each row operation preserves the pair equations (a common dilation permutes their lags). The remaining quotient has principal value 1, so both rows have the same deficient letter. The 17-site mask \(A\) of that letter in the first row must map to its corresponding color mask \(B=S A\) in the second row, with multiplication by binary cyclic convolution.

An affine map fixing \(A\) fixes its centroid modulo 53. A common translation centers this mask without altering the quotient. About zero the two order-four multipliers, 23 and 30, generate the same subgroup. An invariant 17-set consists of zero and four of the 13 nonzero quartets. This gives exactly 715 masks at each support. Only dilations fixing \(S\) can be used to identify them in the normalized search. In particular the six supports with trivial stabilizer each retain their own inventory. For the quartic support the residual subgroup has order 13 and acts freely, since an invariant 17-set cannot be a union of size-13 orbits and the fixed origin.

Discard images of size other than 17. The [necessary moment condition](ternary-lift.md#centered-moments-of-the-deficient-masks) requires \(-m_2(A)-m_2(B)\) to be a square, allowing zero, where each moment is centered at its own centroid. Because multiplication by 23 negates squares of coordinates modulo 53 and permutes \(A\), \(m_2(A)=0\). Centering \(B\) for this calculation leaves its original coordinates in the convolution and lag checks.

| Support mask | Dilation stabilizer order | Raw masks giving output size 17 | Orbit representatives passing the moment test |
|---:|---:|---:|---:|
| 738835574146 | 1 | 9 | 3 |
| 8976818252114 | 1 | 14 | 4 |
| 81536280954894 | 1 | 10 | 9 |
| 97001837431075 | 1 | 10 | 4 |
| 140808433329410 | 1 | 8 | 5 |
| 175925667430658 | 1 | 7 | 3 |
| 796115423306754 | 13 | 13 | 1 |

For a second row with the symmetric deficient mask, exchange rows first. The inverse of a binary unit with support \(S\) has support \(-S\) by the Hermitian identity; this is in the same dilation class. The argument imposes no symmetry on the majority colors. It covers the stated order-four symmetry at the minimum nonmonomial quotient weight.

## Completing the candidate masks

For each of the 29 cases let \(F\) be one of the remaining color masks and \(G=S F\). Impose \(F\cap A=G\cap B=\varnothing\) by binary elimination on the 36 sites outside \(A\). Since \(|S|\) is odd, the third mask maps to the complement of \(B\cup G\). Every kernel vector therefore yields physical color masks. The [enumerator](binary-unitary-order-four53.py) checks both majority sizes, then the joint counts of equal and forward color increments at each lag against 34 and 36. The remaining increment must occur 36 times. Majority colors are ordered throughout.

The rank is 16 in every case. The [complete receipt](binary-unitary-order-four53.json) has all 29 case records in fixed support and mask order, with the source pins, ordered counts and 52 successive lag counters. Its SHA-256 is `3ab4cc39229259138f4148ff96ececaa7025372df12d94306e0f8921311928b8`.

| Condition, accumulated across the 29 cases | Ordered completions |
|---|---:|
| Physical colors in both rows | 30,408,704 |
| Balanced first row | 4,017,044 |
| Both rows balanced | 2,121,488 |
| Pass lag 1 | 188,800 |
| Pass lags 1–2 | 16,184 |
| Pass lags 1–3 | 1,408 |
| Pass lags 1–4 | 134 |
| Pass lags 1–5 | 8 |
| Pass lags 1–6 | 0 |

A [separate control](binary-unitary-order-four53-control.py) splits the 36 free sites into two sets of 18 and exhausts their subsets. It joins them when their images on the forbidden output mask agree, checks the integer lag counters using right rotations and checks the last candidates at each mask with literal digit comparisons. All 29 independent subset joins reproduced the complete counters, and 194 final candidates also passed through the literal-digit check.

From the extension directory, the first command replays the kernel search and compares all records. The second runs the subset joins.

~~~sh
python3 -IB binary-unitary-order-four53.py --replay binary-unitary-order-four53.json
python3 -IB binary-unitary-order-four53-control.py
~~~
