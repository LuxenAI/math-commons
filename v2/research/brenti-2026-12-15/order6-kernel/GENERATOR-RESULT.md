# Generator return value (workflow wf_8f63387d-a4e)

Structured return of the agent that wrote the generator, the certificate, S1 and S2. Same operator.

## outcome

certified

## a0

8

## certificate

/home/user/math-commons/v2/research/brenti-2026-12-15/order6-kernel/cert_m6_a8.json

## sha256

8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e

## s1_pass

True

## s2_pass

True

## leaves

18734

## leaf_minors

29615323530

## details

Theorem A6 (computer-assisted, exact): K_{6,8}(s) >= 0 for all real s_0 < ... < s_5. This uses the same Bernstein-subdivision scheme and JSON format as order5/order-kernel/certifier (fields m, a, D, tops, tree, stats; no wall-time field). The generation is deterministic: the regenerated certificate is byte-identical, with the same sha256.

Certificate numbers: m=6, a=8, D=12. There are 18564 = C(18,6) top patterns, 18775 nodes, 41 internal nodes and 18734 leaves. Max dyadic level is 2. Only 26 tops needed subdivision, all with cells in 0..3 (for example [1]^6, [0,1^5], [1^5,c], [1,2^5], [3]^6). Leaf minors: 29,615,323,530. Of these, 12,528,819,499 are > 0 by the float filter, 16,884,003,979 are structural zeros, 198,471,836 are 0 by multimodular evaluation, 4,028,216 are > 0 by multimodular evaluation, and 0 are negative. 3060 leaves are all-zero; this equals the number of cell tuples with some c_l >= a+l. At most 5 primes were needed.

Exact arithmetic, in C (minors.c and check6.c):
- Float filter on columns scaled by powers of two, using a prefix/suffix exterior-power recursion vectorised over the Bernstein index, with a computed abs-permanent P^. The proven bound is |d^ - det| <= 27u P^, and the threshold used is 2^-47 P^ + 2^-1000.
- P^ == 0 means a structural zero.
- Otherwise the sign is decided exactly from residues modulo R primes in (2^61, 2^62). R comes from the Hadamard bound, and the sign is recovered by Garner's algorithm with symmetric digits.
- No GMP is needed.
- Wall time: generation about 2.5 min with 2 parallel parts; the independent check about 2 min with 2 parts.

Validation:
(1) The C generator regenerates the order-5 trees for (2,1), (3,4), (4,5) and (5,7), identical to the existing certificates. Counts: 3/6, 65/7936, 375/686,610 and 3068/200,121,493. (5,7) takes 1.7 s instead of 94 s.
(2) Kernel versus exact Python Bareiss: 3000 synthetic near-singular 6x6 matrices (up to 140-bit entries; 746 zero, 1127 positive, 1127 negative) and 14 real interval tuples. All agree exactly.
(3) Negative control: K_{6,7}(4/3,3/2,5/3,11/6,2,13/6) = -263466591261208422452131/1844425453172130743527810942933614915832145510400000000, about -1.43e-31. The (6,7) generator does not close: it hits depth 10, both in the full run and on top (1,1,1,1,2,2). The checker rejects an all-leaf (6,7) certificate.
(4) Separate checker check6.py: Cox-de Boor pieces with de Casteljau halving, lcm scaling, first-column Laplace, and different primes. Its full run is OK: part 0/2 has 9365 leaves and 14,795,512,290 minors; part 1/2 has 9369 leaves and 14,819,811,240 minors. It also rejects 4 tampered certificates.
(5) The original order5 check.py, run unchanged on cert_m6_a8.json, passes 4 of 97 parts (74, 77, 78, 84): 826 leaves and 1,205,756,461 minors (4.1%), with counts identical to check6. A full check.py run would take an estimated 20 CPU-hours and was not done.

S1 (exact): K_{6,8}(sigma+l, l=0..5) > 0 for sigma = 1/2, ..., 15/2. The smallest value is 1/737359976432916945401117829876660625056202752000000000 (about 1.36e-54) at sigma = 15/2; the value at sigma = 1/2 is about 8.21e-18. K is 0 at sigma = -1/2 and 17/2.

S2 (exact): D_6(n,k) > 0 for all 0 <= k <= n <= 60 (1891 values; only n <= 6 is needed). Examples: D_6(6,0) = 786718176802191500263111; D_6(n,n) = 1.

Sanity checks T1 (E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 25) and T2 (collocation determinant > 0 for p <= 40, 1100 cases) both pass.

With the window argument, Theorem B6 follows: D_6(n,k) > 0 for all 0 <= k <= n.

Not claimed or not covered:
- No independent review. The generator and check6 are by the same author in the same session and share the arithmetic design.
- No Lean formalisation.
- C3 (the Fekete-type reduction at r = 6) and the order-5 Theorem B were not re-verified. So "every minor of order <= 6 is >= 0" is conditional on them.
- Trusted components: gcc and IEEE binary64, CPython, and the classical results (composition formula, total positivity of B-spline collocation, Schoenberg-Whitney, total positivity of the Bernstein basis).

Compute used: about 50 min of wall time with at most 2 of my processes, under nice and ulimit -v 4000000. No commits or pushes. Full reproduction: run_all6.sh, log in logs/run_all6_out.txt.

