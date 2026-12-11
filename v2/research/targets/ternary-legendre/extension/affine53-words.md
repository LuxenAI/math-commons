# Direct search over words for an affine-copy pair at length 53

<!-- digest -->
**No length-53 ternary Legendre pair consists of affine copies**, even allowing a permutation of the three symbols. The [even spectral norm](affine53-even.md) was already impossible. In the odd case the direct word search covered all **11,723,100,775** classes of size-17 position sets and found zero pairs. This leaves the problem for two unrelated words open.
<!-- /digest -->

## The binary system for one 17-set

Write $E,F,G$ for the three binary indicator polynomials of a length-53 word, with respective weights 17,18,18. Let $\zeta$ be a primitive 53rd root. The [reduction over the complex numbers](real-pair.md#decimations) shows both autocorrelations must be real and the only possible slope is $u=\pm23$. The [even-energy calculation](affine53-even.md) excludes even spectral norms. These steps allow arbitrary affine shifts and symbol permutations.

Reduce cyclic polynomial coefficients modulo two. The polynomial $\Phi_{53}$ is irreducible because 2 has order 52 modulo 53. Evaluating at 1 and at a primitive root therefore identifies the cyclic group ring with $\mathbb F_2\times\mathbb F_{2^{52}}$. No indicator of a proper nonempty set vanishes in the second field because the only nonzero multiple of $\Phi_{53}$ of degree at most 52 is the all-ones polynomial $J$. The first coordinate of $E$ is 1. Thus $E$ is invertible in the entire cyclic ring.

Reality requires $E\bar F=\bar E F$ over the integers at a primitive root, where the bar inverts the position. The primitive projection $t=F/E$ modulo two belongs to the fixed field $\mathbb F_{2^{26}}$. The unique symmetric lift $T$ of $t$ with augmentation zero is
$$
     T=\sum_{i=1}^{26} r_i(Z^i+Z^{-i}),\qquad r_i\in\mathbb F_2 .
$$
Indeed this 26-dimensional space injects at the primitive root. Its elements have zero constant coefficient and do not include $J$. Since $F(1)=0$, the equality $F=ET$ holds in the entire cyclic ring. Replacing $F$ by $G$ adds $1+J$ to $T$, toggling all 26 variables. We choose $r_{26}=0$ to count each unordered choice once.

Set $A=E\bar E$. The reduced spectral energy at a primitive root is $Q=A(1+t+t^2)$. The complex equation $Q+\sigma_u Q=36$ forces $Q$ invariant under $u$ modulo two. In the cyclic ring $A(1+T+T^2)$ and its $u$-image have the same augmentation, so equality of primitive projections forces equality of all coefficients. The ring element is symmetric. It suffices to equate its coefficients at $2^j$ and $23\cdot2^j$ for $0\le j<13$. Squaring is linear over $\mathbb F_2$. These are thirteen affine binary equations, in addition to the seventeen requiring the coefficients of $ET$ to vanish on $E$. The [solver](affine53_binary.cpp) row-reduces the system in 25 variables and enumerates every free assignment.

For odd spectral norm $1+t+t^2$ must be nonzero. The quadratic-residue and nonresidue subsets of the 52 nonzero positions represent the two forbidden roots since squaring interchanges the sums and their sum is 1 at the primitive root. Exactly one has $r_{26}=0$. For each remaining solution, form the binary $F$, require weight 18, and set $G$ to the complement of $E\cup F$. Test the integer equations $|E\cap(F+s)|=|F\cap(E+s)|$ at all 26 lags up to sign. These equations recover exact reality because $E+F+G=J$. For a real word the number of either unequal cyclic difference is $(53-M(s))/2$, where $M(s)$ is the number of agreements. The pair condition for the 23-decimation is therefore exactly $M(s)+M(23s)=34$. Thirteen tests suffice by inversion and $23^2=-1$. The [separate witness checker](affine53_orbit_audit.py) checks every cyclic difference for both words should one survive.

## Counting and generating every size-17 class

Every 17-set has a unique translate with sum of positions zero modulo 53, since 17 is invertible. Write its nonzero positions as $2^j$. Multiplication by a unit rotates their 52-bit exponent list. The list has weight 16 if the set contains 0 and weight 17 otherwise.

For weight $w$, the number of centered subsets of the 52 nonzero residues is
$$
     C_w=\bigl(\tbinom{52}{w}+52(-1)^w\bigr)/53.
$$
In the character sum for the zero residue the constant character contributes the binomial coefficient. Each other character contributes the coefficient of $t^w$ in $(1+t^{53})/(1+t)$. For the cyclic rotation action, the only possible nonidentity stabilizers divide 2 or 4 and occur at weight 16. The involution fixes $\binom{26}{8}$ sets. Each of the two order-four rotations fixes $\binom{13}{4}$. All these fixed sets are centered because each position occurs in an opposite pair.

| Nonzero weight | Centered subsets | Rotation classes | Trivial stabilizer | Order two | Order four |
|---|---:|---:|---:|---:|---:|
| 16 | 195,531,971,739 | 3,760,260,297 | 3,760,200,182 | 60,060 | 55 |
| 17 | 414,067,704,856 | 7,962,840,478 | 7,962,840,478 | 0 | 0 |

A [second count](affine53_orbit_audit.py) uses dynamic programming for centered sets and Burnside's formula for the full affine group. The [orbit generator](affine53_orbits.cpp) splits the exponent list after 32 bits. Its prefix follows the current period as long as the bits agree. A larger next bit would make a rotation exceed the prefix. A smaller bit starts a new period. At the join each suffix is chosen by weight and residue of the position sum. A final comparison with **every rotation** retains one maximal representative, including the periodic cases. Summing orbit sizes should recover 609,599,676,595 centered subsets as a second coverage test.

## Symmetric control

There are only $\binom{26}{8}$ centered 17-sets fixed by inversion. The [separate search](affine53_symmetric_classes.cpp) directly chooses eight opposite pairs together with zero and reduces them by cyclic rotations. It recovers 60,115 classes. Among them 59,141 binary systems are consistent, giving 1,948,320 partitions before oddness and 1,947,868 after oddness. Of these **369,655** are balanced, all are real and none forms an affine pair. If $E=\bar E$, then reality at the primitive root and $E\ne0$ force $F=\bar F$. Thus this count also isolates all reflection-centered words in the real stage of the main search. Counts identify the two equal-sized symbol classes with one another as above. We do not further divide these coloring counts by stabilizers of $E$.

## Complete result

All eight shards finished successfully. Their 8,799 disjoint cuts produced 11,723,100,775 classes with total orbit size 609,599,676,595, agreeing with both analytical counts. The [deposited receipt](affine53-word-receipt.json) contains all terminal checkpoints, the two source hashes and the executable digest. The code used for the full run is [pinned here](https://github.com/LuxenAI/math-commons/tree/cb168eb75521b1b75584993ddbaa9e7fae3a7b04/v2/research/targets/ternary-legendre/extension).

| Filter | Remaining |
|---|---:|
| Centered suffix joins | 29,932,832,487 |
| Orbit representatives | 11,723,100,775 |
| Consistent binary systems | 713,121,838 |
| Solutions up to exchanging the two 18-sets | 737,926,859 |
| Odd energy | 737,747,783 |
| Balanced | 193,893,722 |
| Exact real autocorrelation | 369,730 |
| Exact match against the 23-decimation | **0** |

The separate symmetric enumeration accounts for 369,655 of the real colorings. Exactly **75** have asymmetric 17-sets. This intermediate count is useful for checking a subsequent scan that retains the words themselves. The 75 colorings were tested against their specified affine partner here. An arbitrary partner is a different question.

Run `python3 -IB affine53_orbit_audit.py --receipt` for a short accounting check. A new run using the commands below recomputes the mathematical search.

## Replay

From this directory, use C++17 and Python 3.8 or later on a POSIX host. A full word scan takes several CPU hours. Set the worker count to the desired local concurrency.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 affine53_binary.cpp -o "$D/one"
c++ -O3 -std=c++17 affine53_symmetric_classes.cpp -o "$D/sym"
c++ -O3 -std=c++17 affine53_orbits.cpp -o "$D/orbits"
"$D/one" --selftest
"$D/sym"
python3 -IB affine53_orbit_audit.py
"$D/orbits" --plan
for j in 0 1 2 3 4 5 6 7; do
  "$D/orbits" --solve --slice "$j/8" --checkpoint "$D/run-$j.ck" --details > "$D/run-$j.log" 2>&1 &
done
wait
python3 -IB affine53_orbit_audit.py --complete "$D"/run-?.ck
~~~

The default cut depth gives 8,799 disjoint prefixes. Each completed cut is saved atomically. Resume with the same source, executable and flags. The checkpoint covers input parameters and counters. It does not store the executable hash, so preserve it separately. A complete result additionally requires the totals above. Use `--progress` in place of `--complete` to read an unfinished scan. The [same-owner audit](affine53-orbit-review.md) independently used the available digits of $F$ as variables and reproduced the 1,552 masks in the first eight production cuts. The eight single-mask self-tests compare Gaussian elimination against all $2^{25}$ choices per mask. They include a symmetric real positive control and two asymmetric positive controls for the binary system.
