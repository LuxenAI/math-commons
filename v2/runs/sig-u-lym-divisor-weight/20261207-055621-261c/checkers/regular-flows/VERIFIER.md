# Checklist for certificate "regular-flows"

This list comes from the problem statement and the one-line claim. It does not use the generator.

Statement: N = 2^6 3^4 5^3 7^2 11 = 349272000. Antichains are taken in the divisor poset and weighted by W(S) = sum of Omega(d). Part (b) asks for max W(S).

Claim: for each k = 0..15, positive integer weights lie on cover pairs x < y with Omega(x) = k. The weights at every rank-k divisor sum to N_{k+1}, and the weights at every rank-(k+1) divisor sum to N_k.

Strongest precise reading checked: the data gives a valid "regular flow" between every pair of consecutive ranks of the divisor lattice of N. This implies the LYM inequality there, so max W(S) = max_k k*N_k.

1. Model (independent of the data): the primes are prime, and prod p_i^{a_i} = 349272000. Divisors of N, found by trial division, are in bijection with the exponent box [0..6]x[0..4]x[0..3]x[0..2]x[0..1]. Omega(d) is the coordinate sum. a | b holds exactly when the coordinates satisfy a <= b. A cover holds exactly when b/a is prime, which is exactly when y - x is a unit vector.
2. Header: the exponents are [6,4,3,2,1] and the primes are [2,3,5,7,11]. These match the statement.
3. rank_sizes is recomputed from the box and from the divisor enumeration. It must equal the data (17 entries, N_0..N_16).
4. levels: exactly 16 entries with k = 0..15, each appearing once.
5. Every edge [x, y, w] is well formed. x and y are integer 5-vectors inside the box with sum(x) = k, y - x is a unit vector, and w is an int (not a bool or float) with w >= 1.
6. No (x, y) pair is listed twice, within a level or across levels.
7. Lower regularity: every rank-k vector has outgoing weight sum N_{k+1}. All N_k vectors are checked, including any with no listed edges.
8. Upper regularity: every rank-(k+1) vector has incoming weight sum N_k. All N_{k+1} vectors are checked.
9. Consequence (Lubell-type chain measure): a random walk starts at 1 and steps x -> y with probability w(x,y)/N_{k+1}. It gives exact Fraction probability 1/N_k to every rank-k divisor. Each walk is a maximal chain, so for any antichain S, sum over S of 1/N_{Omega(d)} <= 1 (LYM).
10. Bound: W(S) <= max_k k*N_k * sum 1/N_{Omega(d)} <= M := max_k k*N_k.
11. Attainment: the full rank level at the argmax is an antichain (pairwise non-divisibility is checked on integers) and its weight is exactly M.
12. Independent cross-check that does not use the certificate: weighted Dilworth via exact integer max-flow. The max weight antichain is sum w - maxflow, and it must equal M.
13. Negative controls: corrupted copies of the data must each be rejected. The corruptions are:
    - one weight +1
    - one edge deleted
    - an alternating 6-cycle shift that keeps every vertex sum but makes a weight negative
    - an edge split into duplicate entries
    - a rank_sizes entry changed
    - an edge redirected to a non-cover pair
    - a weight given as a float
    - a level removed
    - the exponents changed
