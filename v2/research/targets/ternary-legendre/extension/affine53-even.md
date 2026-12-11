# No even energy for an affine copy at length 53

<!-- digest -->
If two length-53 ternary Legendre words are related by an affine change of positions and a permutation of symbols, their common integral energy norm must be **odd**. An exhaustive search using exact arithmetic tests every even-energy profile without a size bound on the phase denominator. Of 5,176 profiles passing the spectral bound, four admit a divisor that survives the character test. None of the four permits even the first required digit class. The odd-energy case is outside this calculation.
<!-- /digest -->

## What is enumerated

Use the [affine reduction](real-pair.md#decimations) and the [energy coefficients and valuation results](affine53-norm.md). The slope is $u=\pm23$, both autocorrelations are real, and neither word can have a reflection center. Write $N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)$, where $Q=|\widehat X(1)|^2/3$, for $K=\mathbb Q(\zeta_{53})$ and its real subfield $K^+$. The two words have Galois-conjugate energies and the same $N$. We suppose $N$ even. As 2 is inert in $K^+$, this means $Q\in2\mathcal O_{K^+}$. Its coefficients at the primitive root are all equal modulo 2 by the integral cyclotomic basis, and its coefficient at zero is 18. Thus the 13 independent nonzero-index coefficients $d_i$ are even. Set $a_i=d_i/2$, $h_i=2^i\bmod53$ for $0\leq i<13$ and $e_s=\zeta^s+\zeta^{-s}$. The energy satisfies
$$
 Q=18+D,\quad D=2\sum_{i=0}^{12} a_i(e_{h_i}-e_{23h_i}),\qquad
 \sum_i a_i^2\le 19.
$$
The last bound follows from $\sum_i d_i^2\le79$. Multiplying frequency by 2 rotates the full 26-entry coefficient list $(a,-a)$, since $2^{13}\equiv -23$ and $2^{26}\equiv-1\pmod{53}$. Consequently the search need consider only the lexicographically greatest list in each rotation orbit. Its first entry is the largest absolute entry, ranging from zero to four. The [generator](affine53_even.cpp) fixes that first entry and recursively tries every remaining value within its absolute value and the remaining squared-sum budget. It accepts precisely the maximal representatives, including those fixed by some rotations.

An independent count before the spectral test uses Burnside's lemma. The identity fixes 221,380,721 lists by the coefficient sum through degree 19 in $(\sum_{i=-4}^4 t^{i^2})^{13}$. An odd rotation fixes only zero: its thirteenth power negates the list. Each of the twelve nonidentity even rotations has order 13. Invariance determines all 13 entries from the first and gives them a common absolute value, which must be zero or one. All three choices occur, as witnessed by the alternating lists. Thus the count is $(221380721+13+12\cdot3)/26=8,514,645$.

At each of the thirteen frequencies $k=h_j$ the two energies require $|\sigma_k D|<18$. Use the [certified cosine intervals](affine53_norm.py) for $c(s)$, the nearest integer to $256 e_s$. For each row compute
$$
 z=\sum_i a_i\bigl(c(kh_i)-c(23kh_i)\bigr).
$$
Discard only if $|z|-\sum_i|a_i|\ge 9\cdot256$. The other frequencies have the same absolute values by reflection and by $\sigma_u D=-D$. The integer interval test can retain extra profiles near the boundary, which are passed to the following steps.

## From profiles to divisors

For each of the 5,176 profiles left, the [driver](affine53_even.py) takes the determinant of multiplication by $18-D$ on the integral basis $e_1,\ldots,e_{26}$ of $K^+$. This tests the Galois conjugate given by $u$, so the sign matches both the local root indices and the [norm helper](real_pair.py). The positive norm must be at most $18^{26}$ by AM–GM. The [valuation result](affine53-norm.md#the-exponent-at-2) gives $v_2(N)=26$, and every odd prime divisor must be $1$ or $-1$ modulo 53. Factor the odd part, prove primality of each reported factor, and verify the product. If $q=-1\bmod53$ and $q=2\bmod3$, then each local exponent in $K^+$ must be even by the [valuation lemma](order29.md#common-ideal-valuations), since $K/K^+$ is inert at those places and the real residue degree is one. In particular the rational exponent must be even.

For $q=1\bmod53$, [exact evaluation at lifted roots](ideals53.py) gives the individual exponents $v$ of $18-D$ at the pairs of roots indexed by $\{j,-j\}$. Their sum is checked against the rational norm exponent. Let $t$ be the signed valuation of the common phase $r=E/\bar E$, so its conjugate place has valuation $-t$. The valuation lemma gives $|t|\le v$. If $q=2\bmod3$ then $v$ is the sum of the two nonnegative ideal exponents whose difference is $t$, so $t\equiv v\bmod2$. All nonzero $t$ must lie at split primes because the other possible primes are fixed by conjugation. The list of signed valuations must be nonempty or the word would have a reflection. Reversal negates every sign without changing its real energy, so the first nonzero $t$ can be taken positive. The [affine norm congruence](real-pair.md#decimations) requires $\prod q^{|t|}=1\bmod 3$. This enumeration imposes no upper or lower bound on the denominator.

| Stage | Discarded at stage | Profiles remaining |
|---|---:|---:|
| Certified spectral test on rotation representatives | 8,509,469 | 5,176 |
| Positive norm within the AM–GM bound | 179 | 4,997 |
| Exponent of 2 equals 26 | 1 | 4,996 |
| Every odd prime divisor is $\pm1\bmod53$ | 1 | 4,995 |
| Inert-prime parity | 1,908 | 3,087 |
| At least one allowable signed divisor | 480 | 2,607 |
| [Jacobi character obstruction](character53.md) | 2,603 | 4 |
| Binary indicator of weight 17 | 4 | **0** |

## The four final checks

There are 8,297 candidate signed divisors involving 3,477 distinct split primes. At each prime, the Jacobi vector is checked for its cyclic correlations, squared norm and vanishing at all 26 prescribed roots in the residue field. The verified vectors give the [class character](character53.md#the-test). Exactly four divisors have zero character. The following table gives their complete signed support as $(q,j,t)$, with the index convention of that test.

| Signed prime-ideal divisor | Compatible weight-17 indicators |
|---|---:|
| $(44203,14,1),(322219543,10,-1)$ | 0 |
| $(106213,26,1),(69678571,11,1),(3202530937,5,1)$ | 0 |
| $(2333,22,1),(3499,1,-1),(6361,11,1),(38732356541,9,-1)$ | 0 |
| $(107,3,1),(1061,11,-1),(1940465467495759,2,1)$ | 0 |

For each survivor the [phase recovery](phase.py) returns $h,b$ with $b(\zeta)/h$ verified to have the stated divisor, all conjugate absolute values one and the required sign at $1-\zeta$. This determines the desired phase up to multiplication by a 53rd root of unity, absorbed by a translation of the word. The [binary reconstruction](binary.py) row-reduces the integer system for $hE=b\bar E$ together with the required weight. It verifies the free-variable parametrization, tries all assignments via a two-part subset-sum join, and keeps only binary pivots. Every survivor gives an empty set already at weight 17. Failure of lattice reduction to produce a verifiable vector or phase would stop the replay. No such failure occurred.

## Replay

Use Python 3.12, python-flint 0.9.0 and a C++17 compiler. From this directory run

```sh
c++ -O3 -std=c++17 affine53_even.cpp -o /tmp/ternary-affine53-even
python3 -B affine53_even.py /tmp/ternary-affine53-even
```

The default run constructs every Jacobi certificate anew. An optional `--read-vectors PATH` reads existing lines of the form `q v0 ... v52`, checks every vector it uses and constructs missing vectors. The generator's 5,176-line output has SHA-256 `c4a2383e9e24b3f2800b00f269833cb7c0aebe8a65cb11fd0f34a6212c917dfe`. The cubic binary condition in the [local analysis](affine53-norm.md) was not needed for this computation. This result concerns a pair in which the words are affine copies; it does not establish unrestricted nonexistence at length 53.
