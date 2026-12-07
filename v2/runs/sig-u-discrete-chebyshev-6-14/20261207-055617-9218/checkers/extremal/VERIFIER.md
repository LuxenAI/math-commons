# Checklist for certificate "extremal"

Taken from the problem statement and the claim only. The checker reads nothing else.

Claim, made precise: let S be the set of real polynomials P of degree at most 6
with |P(k)| <= 1 for k = 0..14. Then max over S of P(15) = 90421/7371, and
this fraction is reduced.

The proof has two parts:
- Upper bound (duality): pick 7 distinct nodes x_j in {0..14} and weights w_j with
  sum_j w_j x_j^e = 15^e for e = 0..6. By linearity, P(15) = sum_j w_j P(x_j)
  for every P of degree <= 6. So P(15) <= sum_j |w_j| |P(x_j)| <= sum_j |w_j|.
- Attainment: an explicit Q in S with Q(15) = sum_j |w_j|.

Checks (all arithmetic uses int and Fraction):
1. Parse: every number is an int or a strict string "p" or "p/q", with q != 0.
   Floats and booleans are rejected.
2. Answer: it parses to 90421/7371 (the claimed value), the string is reduced
   (gcd(p, q) = 1, q > 0), and it is a positive rational.
3. Nodes: there are 7 of them, each an integer in [0, 14], all distinct.
4. Weights: there are 7, one per node.
5. Moment identities: sum_j w_j x_j^e = 15^e for each e = 0..6 (7 separate checks).
6. Cross-check: w_j equals the Lagrange basis value l_j(15), computed from the
   nodes alone. This is not needed for the proof, but it is a consistency check.
7. Upper bound: sum_j |w_j| = answer.
8. Q: there are exactly 7 rational coefficients, so deg Q <= 6.
9. Q values: there are 16 listed values, and each equals Q(k) computed by Horner
   from the coefficients (k = 0..15).
10. Feasibility: |Q(k)| <= 1 for each k = 0..14, using the values computed from
    the coefficients.
11. Attainment: Q(15) (computed) = answer.
12. Equality conditions (consistency): Q(x_j) = sign(w_j) at each node, and every
    w_j is nonzero.
13. Negative controls: corrupted in-memory copies must each be rejected by the
    same verification function. The corruptions are: perturbed answer, perturbed
    weight, perturbed coefficient, Q scaled by 1001/1000 with consistent values,
    a node outside [0, 14], a duplicated node, an inexact decimal string smuggled in, and an
    unreduced answer string.

The checker prints VERIFIED, and then the final JSON line with ok = true, only
if checks 1-12 all pass on the real data and every negative control is rejected.
