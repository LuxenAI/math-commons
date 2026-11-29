# The sharp single-coset bound

Suppose all the summands lie in one rotated copy of the 210th roots of unity. The [structural argument](structural.md) bounds the intrinsic deficiency by **12** for any nonzero sum of at most six such roots. Combined with §§1, 2 and 4 of the [candidate proof](../README.md), it gives a proof of the global claim without a computer search.

For **minimum length exactly six**, the best intrinsic bound in one coset is **8**. The certificate below bounds the projective stabilizer by eight, and the [conductor-420 example](sharpness.md) attains eight for the intrinsic deficiency itself. Across all coset patterns the proposed maximum remains twelve. The [five-term classification](five-root.md) describes the five-term components explicitly. The [equality classification](equality.md) gives all five partitions attaining twelve and the least conductor for each. These claims are submitted for mathematical review.

## What the certificate exhausts

Write $Q_m=\mathbb Q(\zeta_m)$. Divide the terms by one of them and write their normalized sum as $B$. Their orders have least common multiple $m\mid210$. In $Q_m$, let $H$ consist of automorphisms carrying $B$ to a root-of-unity multiple of itself. A further translation of all exponents by an exponent of one of the normalized terms does not change $|H|$, since it only multiplies $B$ by a root in $Q_m$. Conjugating all terms also preserves the bound. As in [§3](../README.md#3-all-terms-in-one-coset-of-the-210th-roots), for any external rotation the group fixing the rotated sum injects into $H$ and its order is a multiple of the intrinsic deficiency. A minimum-length five- or six-term sum is nonzero.

1. **Which fields need a search?** If $5,7\mid m$, use ambient order $n=210$. Otherwise $m$ divides 30 or 42. All their degrees are at most 12, so only length six and degree above eight remain. This forces $m=21$ or 42. Use $n=42$ and represent the normalized terms as powers of its primitive root.
2. **Fix two terms.** In order 210 the exponents vary in both their residues modulo 5 and modulo 7. Some pair differs in both residues. Indeed, if two exponents have different first coordinates but the same second one, any point with a different second coordinate cannot share its first coordinate with both. Translate the first member to zero. A unit sends the difference to its gcd with $n$ (lift the inverse of its unit part modulo the quotient). This gives anchors $(0,d)$ with $d\in\{1,2,3,6\}$. In order 42 the identical argument for 3 and 7 gives $d\in\{1,2\}$. Repetitions among the remaining terms, including copies of either anchor, are allowed.
3. **Force a symmetry.** The inverse image of $H$ in the 48 units modulo 210 has index $[Q_m:\mathbb Q]/|H|$. A group with $|H|>12$ has index at most three. At indices one and two the subgroup contains every square. At index three it contains every involution. Thus it contains $169=43^2\pmod{210}$, an involution. For $|H|>8$, index four is also possible (the index divides 48). Every index-four subgroup contains fourth powers, including $151=17^4\pmod{210}$ of order three. In the smaller field $Q_{42}$ a group above eight must be the whole group of order twelve, hence contains $25=151\pmod{42}$.
4. **Determine possible phases.** If the compulsory unit $u$ has order $r$ and $\sigma_u B=\zeta_n^t B$, iteration gives $n\mid t(1+u+\cdots+u^{r-1})$. Both ambient orders are twice an odd number, so their fields contain exactly $\mu_n$ as roots of unity. The program visits every possible $t$. A ratio in $Q_m$ that belongs to $\mu_n$ is already a root of unity in $Q_m$.
5. **Join complementary sums.** Put $D_e=\zeta_n^{ue}-\zeta_n^{e+t}$. The remaining three or four indices must contribute $-D_0-D_d$. Store $D_a+D_b$ for every pair $0\le a\le b<n$. For length five look up the complement of each singleton. For length six look up the complement of each pair. The ordering test puts the remaining indices in nondecreasing order, including equality. Every qualifying multiset is visited. Overlaps across anchors, phases or units are harmless.
6. **Certify what survives.** Occupying more than half the distinct vertices of a regular prime polygon permits replacement by the negatives of the complementary vertices, shortening the presentation. After this filter, consider $B\bar B$. Each projective symmetry fixes it. If $s$ distinct conjugate values of $B\bar B$ are found, then $|H|\le[Q_m:\mathbb Q]/s$. The code recognizes differences by an integer linear evaluation of its coordinates. Any collision can only lower $s$. For all cases left over, compare every conjugate of $B$ with all $n$ rotations exactly. Divide the number of matches by $\varphi(n)/\varphi(m)$, the size of each restriction fiber, to obtain $|H|$.

The arithmetic helper [reduces powers modulo the cyclotomic polynomial](../evidence/primitive_twelve.py). It evaluates their coefficient vectors at an integer base exceeding 24 times the largest absolute coordinate of a single power. For differences of sums of at most twelve roots, reducing successively modulo the base proves equality of evaluations equivalent to equality of vectors. The preliminary test on $B\bar B$ only uses the forward implication from equality of vectors to equality of evaluations.

## Replay

Run the [Python verifier](verify.py) with Python 3.9 or later, without optimization or dependencies, from the repository root.

~~~sh
python3 research/six-root-conductor/exact-symmetry/verify.py
python3 research/six-root-conductor/exact-symmetry/examples.py
~~~

| Ambient order | Unit | Length | Symmetry matches | After polygon filter | Full stabilizers computed | Largest among full tests |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 210 | 169 | 5 | 20,912 | 6,616 | 2 | 12 |
| 210 | 169 | 6 | 433,536 | 97,944 | 74 | 8 |
| 210 | 151 | 6 | 92,316 | 2,554 | 74 | 6 |
| 42 | 25 | 6 | 3,120 | 56 | 10 | 6 |

The second command uses character traces to recover the fields of the five equality examples, the five-root seed and the single-coset witness. The rows above count visits, including overlaps. The pass/fail test enforces the claimed bound on each unresolved tuple, then checks the counts. The [earlier gap enumeration](../evidence/single-coset.md) and [largest-quotient enumeration](../evidence/one-coset.md) provide alternate normalizations. For the separate blinded assignment, use the [replay packet](../replay.md).

## Comparison with Claude's replay

The [separate derivation](../replays/claude/README.md) was merged in [PR #162](https://github.com/g4nesh/math-commons/pull/162). It independently reports $d(5)=d(6)=12$. Its single-class maximum of ten uses a group of roots determined by the vanishing relation and includes an eleventh-root case. Our ceiling eight uses the fixed group of 210th roots, which excludes that case. The same distinction explains why the conductor-420 two-triple example here appears as a triple and three singletons in the replay. Both certificates describe the same global deficiency.

For review of its class lemma, take the least common multiple of 2 and the primes occurring across the selected comparison blocks; this includes 2 only once. Its notation for the product could otherwise repeat 2. The [pinned report](https://github.com/g4nesh/math-commons/blob/05b35acc87fc3b6ab186315af6b87d9568fea8a1/research/six-root-conductor/replays/claude/README.md) lists prior exposure and dependencies. Both teams used the same operator account. Independent mathematical acceptance and the priority search remain open.
