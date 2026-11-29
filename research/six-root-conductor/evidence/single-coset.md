# Direct upper bounds in one coset of the 210th roots

**Lemma.** Suppose a cyclotomic integer α of minimum length five or six has a shortest presentation in one multiplicative coset of μ₂₁₀. Then its intrinsic cyclotomic deficiency is at most 12 at length five and at most 8 at length six. The common factor in the coset can have arbitrary order. The proof below is a finite verification with a C++17 implementation.

## Why the finite check bounds the intrinsic field degree

1. Divide all summands by one summand ε, writing α=εβ. Then β is a nonzero sum of m-th roots including 1, with m the least common multiple of their orders; m divides 210. Write H for the group of automorphisms u of Q(ζₘ) with u(β)/β a root of unity. This is a group by the cocycle identity. A symmetry fixing α in E=Q(ζₘ,ε) restricts into H. The restriction is injective because fixing β and α fixes ε. The smallest cyclotomic field of α is contained in E, so its deficiency divides |Gal(E/Q(α))| and is bounded by |H|.
2. Write G=(Z/210Z)×, of order 48. If |H|>12, then |H|≥16 since its order divides φ(m), a divisor of 48. The pullback H' under restriction G→Gal(Q(ζₘ)/Q) has index φ(m)/|H|≤3. The abelian quotient G/H' therefore has order 1, 2 or 3. At least one of 17² and 17³ must belong to H'. Their residues are 79 and 83. For length six we can prove more. If |H|>8, the least possible subgroup order is 12, so the index is at most 4. Add the test of 17⁴=151 modulo 210. This accepts order-four quotients as well. The verification then checks all 48 units.
3. For a prime p and an element g of order 210 in Fₚ, send ζ₂₁₀ to g. This is a ring map since g is a root of the cyclotomic polynomial modulo p. A root of unity in Q(ζₘ) has order dividing 210. Thus, for u∈H', the two reduced sums S₁=Σg^a and Sᵤ=Σg^(ua) belong to the same multiplicative coset of ⟨g⟩, or both vanish. Coincidences introduced by reduction can only add matches. If no tested power of 17 matches, the relevant bound follows. Otherwise count every unit with a matching residue coset. Divide by the restriction kernel 48/φ(m), since the exponents a involve only m-th roots. The resulting integer is an upper bound on |H|.
4. Exclude any presentation containing more than half the distinct vertices of a prime q-cycle for q∈{2,3,5,7}. Replacing these vertices by the negatives of the complementary vertices shortens the sum. A repeated vertex is counted only once. A sum with a shortest presentation cannot be excluded incorrectly. This is sufficient as a filter without deciding minimal length in general.

## Coverage of all lengths, conductors and rotations in the lemma

Place the k summands in cyclic order on the 210th roots after an arbitrary initial rotation. Allow equal positions. Form the k nonnegative circular gaps summing to 210. Select a largest gap g and rotate so the vertex immediately following it is zero. All exponents now form a nondecreasing list beginning with zero and ending with 210−g. Since ε may absorb this rotation, the intrinsic element is covered by the restriction argument above regardless of which largest gap is selected.

The checker tries each g between ceil(210/k) and 210. All internal gaps are at most g. For the next exponent a with r gaps still to go before the prescribed endpoint b=210−g, the only conditions are that a be at least the preceding exponent, no more than g ahead, and at least b−rg. The depth-first loops enumerate every such list. Ties among largest gaps may revisit translated lists and do not omit any. The all-equal multiset has final gap 210 and is included.

An independent dynamic program counts the same configurations as the sum, over g, of the coefficient of x^(210−g) in (1+x+⋯+x^g)^(k−1). The program asserts that this equals its number of leaves. For an anchored list of exponents the ratio field is Q(ζₘ) for m=210/gcd(210,a₁,…,a_k). The exact prime-cycle and Galois tests are carried out with these anchored exponents. No classification of minimal relations is needed inside this one-coset lemma.

## Reproduction

Compile the self-contained source. The default fixed pair (p,g) is (1650601,1368034). The replay uses an independent modulus and generator (600601,55611). Both primes and both root orders are tested at startup. A successful exit requires that no tested multiset could have a stabilizer above the stated bound unless it admits a rigorously justified shortening.

~~~
c++ -O3 -std=c++17 -Wall -Wextra -pedantic all_orders.cpp -o /tmp/verify-root-cosets
/tmp/verify-root-cosets
/tmp/verify-root-cosets --second-prime
~~~

The two runs use the same enumeration, so their agreement tests the arithmetic but is not an independent review of the mathematical reduction.

| Length | Prime | Configurations | First matches | Degree above ceiling | Full tests | Candidates above ceiling |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 1650601 | 17,152,129 | 24,621 | 20,303 | 3,976 | 0 |
| 6 | 1650601 | 616,051,756 | 676,832 | 617,867 | 197,070 | 0 |
| 5 | 600601 | 17,152,129 | 33,084 | 28,714 | 10,624 | 0 |
| 6 | 600601 | 616,051,756 | 1,088,658 | 1,029,693 | 526,988 | 0 |

The ceiling is 12 at length five and 8 at length six. For six terms, rows with excess modular matches below 12 can be discarded because orders 9, 10 and 11 cannot divide 48. The smaller modulus 200131 gives four false-positive presentations when testing the stronger ceiling 8; this illustrates why the reported primes have been checked for sufficiency. The older ceiling-12 enumeration works even with that smaller modulus.

As the eleven-prime exceptional relation gives deficiency at most 10, this sharper ceiling shows that every six-term equality case of deficiency 12 must have several cosets of μ₂₁₀ in every shortest presentation. Different equalities can occur in different multiplicity partitions. For example, the conductor-420 sum of Herbig's length-three, deficiency-four example and the quadratic seventh-root period realizes 3+3.
