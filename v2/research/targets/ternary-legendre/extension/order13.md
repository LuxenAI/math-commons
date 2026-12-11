# Excluding residue degree 13 at length 53

<!-- digest -->
For any 17-element subset of $\mathbb Z/53$, its sum of primitive 53rd roots is nonzero at every prime of residue degree 13. No autocorrelation assumption is needed. An exact finite-field search uses fewer than seven million subset sums per rational prime.
<!-- /digest -->

Let $E=\sum_{j\in A}\zeta^j$ where $|A|=17$. If a prime over $q$ of residue degree 13 divides $E$, then $q^{13}$ divides its nonzero absolute norm. [Parseval and AM–GM](prime.md#what-a-nonsymmetric-mate-forces) give
$$
 q \le (17\cdot36/52)^2 <139.
$$
Testing primes through 138 gives exactly $13,47,89,97$ of order 13 modulo 53. The [program](order13.cpp) checks this list and constructs a quotient by a monic polynomial of degree 13 for each prime. It checks that the residue $z$ of the variable annihilates $1+X+\cdots+X^{52}$. Each irreducible factor of this cyclotomic polynomial has degree 13 by the order calculation, so the quotient is a field. Checking a single root suffices. Replacing it by $z^u$ for any nonzero $u$ permutes the 17-subsets.

A cyclic window of 26 positions contains on average $26\cdot17/53$ members of $A$, strictly between eight and nine. Moving one step changes the count by at most one. A window therefore contains exactly eight. Translating it to start at zero multiplies the sum by a unit. Enumerate all $\binom{26}8=1{,}562{,}275$ choices in the first block and all $\binom{27}9=4{,}686{,}825$ choices in the second. Look for a first-block sum equal to the negative of a second-block sum. The table keys contain all 13 coordinates at seven bits each, with no truncation.

Build with a compiler supporting unsigned 128-bit integers and run here.

```sh
c++ -std=c++17 -O3 -Wall -Wextra order13.cpp -o /tmp/order13
/tmp/order13
```

Each prime gives 1,562,275 distinct first-block sums, the expected second-block count and **zero matches**. The replay also requires a known eight-element sum to be present.

Thus for a nonsymmetric real-autocorrelation word of counts $(17,18,18)$, every prime in the divisor of the [common phase](prime.md) is split. Even residue degrees and the prime above 53 are conjugation-stable. The four possible degree-13 primes cannot divide the common ideal because they would divide the 17-element transform.
