# Cyclic partitioned difference families with three blocks at 5, 17, 29, 41 and 53

<!-- digest -->
At the five primes $p\equiv5\pmod{12}$ through 53, the table below gives **every** partition of the cyclic group into three nonempty blocks whose within-block differences cover each nonzero value equally often. Each listed type is a single orbit under a common affine permutation of positions and permutations of the blocks. At 53 precisely two types occur, with sizes $(1,26,26)$ and $(13,14,26)$. Both constructions are known. The exhaustive classification is a separate claim. A [companion census](hopping-split.md) covers the four primes $11\bmod12$ through 59.
<!-- /digest -->

## The classifications

The same question asks for three-valued cyclic words with constant nonzero-shift Hamming autocorrelation $\lambda$, or three-valued zero-difference balanced functions. Indeed an ordered pair of equal symbols at displacement $s$ is precisely a within-block ordered difference $s$. The equivalence on the table is $w_j\mapsto\pi(w_{aj+b})$ with **one common** $a,b$ for all three classes. A convention allowing independent block translations could identify other objects. See [Bao, Buratti and Ji on PDFs and ZDB functions](https://luca-giuzzi.unibs.it/ICA/Volumes/93/Reprints/BICA2021-06-Reprint.pdf#page=3).

| Period | Sizes, with index $\lambda$ | Distinct labeled ternary words |
|---:|---|---:|
| 5 | $(1,2,2)$, 1 | 30 |
| 17 | $(1,8,8)$, 7 | 102 |
| 29 | $(1,14,14)$, 13 | 174 |
| 29 | $(7,8,14)$, 10 | 696 |
| 41 | $(1,20,20)$, 19 | 246 |
| 41 | $(5,16,20)$, 16 | 1,968 |
| 53 | $(1,26,26)$, 25 | 318 |
| 53 | $(13,14,26)$, 19 | 1,272 |

There is also one orbit using exactly two symbols at each length. A single position has one digit and all others have another, giving $\lambda=p-2$ and $6p$ labeled words. The three monochromatic words have $\lambda=p$. In particular even a change of composition cannot produce a constant 6 at 17 or a constant 18 at 53. The [frequency-hopping minima](hopping.md) require only a bound on the worst shift.

## Reduction over three symbols

Regard a ternary word as $f(Z)=\sum_jw_jZ^j$ over $\mathbb F_3$. Adding a constant to every digit is a symbol permutation. Since $p\ne3$ there is a unique such addition giving $f(1)=0$. Let $f^*(Z)=f(Z^{-1})$, $J=\sum_{j=0}^{p-1}Z^j$ and $e=1+J$ in the cyclic ring. Here $e$ has augmentation zero and equals 1 at every primitive root. For the weight $v$ of the normalized word and $R(s)=\sum_j w_jw_{j+s}$,
$$
 p-M(s)\equiv\sum_j(w_j-w_{j+s})^2=2v-2R(s)\pmod3.
$$
If $M(s)=\lambda$ away from zero, the coefficients of $ff^*$ away from zero are constant and the difference between its zero and nonzero coefficients is $c=(p-\lambda)/2$ in $\mathbb F_3$. Its augmentation is zero, hence $ff^*=ce$.

At these five primes inversion of a primitive root is a power of the characteristic-three Frobenius. Each irreducible factor of $\Phi_p$ is therefore fixed by inversion and its field has even degree $f=\mathrm{ord}_p(3)$. On it the involution is the $3^{f/2}$ power. If $c=0$, every primitive component vanishes and the normalized word is zero. Otherwise the solutions in each field form a coset of the cyclic norm-one group of order $3^{f/2}+1$. The positive seed is $e$. For the negative seed use the quadratic character $\chi$ on positions with $\chi(0)=0$. Its integer periodic correlation is $p-1$ at zero and $-1$ elsewhere, by the bijection $j\mapsto j/(j+s)$. It has augmentation zero and its primitive norm is $p=-1\bmod3$.

### One primitive field at 17, 29 and 53

Here $f=p-1$. Shifting a word multiplies its primitive value by a root of order $p$. Negating all digits supplies the factor of order two. Once those two actions are removed, the remaining order at 17 is 193, at 29 it is $5\cdot16493$, and at 53 it is $5\cdot4795973261$. For each length write the order as $AB$ with $A=1$ or 5 and $B$ the large prime. The solver certifies that the indicated factors are prime and constructs generators of orders $A,B$. For well-chosen ternary polynomials $x$ of augmentation one the element $v=x^{3^{f/2}-1}$ has norm one. The implementation verifies the identity and the exact orders of the two powers of $v$ it uses.

Decimation by 3 triples both exponents $(i,j)\in\mathbb Z_A\times\mathbb Z_B$. It fixes $e$ and acts on the quadratic seed by an allowable digit negation. The order of 3 at $B$ is also $p-1$ and $3^{(p-1)/2}=-1$. For nonzero $j$ take the smallest representative among all residues $\pm3^k j$. Its value is at most $B/4$ because for $B/4<j<B/2$ the folded residue $|3j-B|$ is smaller. Folding the remaining powers checks the whole orbit. Each chosen $j$, including zero, is paired with **all** $A$ values of $i$. Consequently the zero sector may repeat a coloring. It cannot lose one. The number of representatives per seed is $A(1+(B-1)/(p-1))$.

### Several primitive fields at 41

At 41, $f=8$ and the five primitive components each have a norm-one group of order $3^4+1=82=2p$. Thus each component independently chooses a root of unity and a sign. Fix the first component's choice by one common positional translation and digit negation. Exactly $82^4=45,212,176$ choices remain per seed. At 5 the same rule gives one choice per seed in its single field. The [component enumerator](hopping_small_census.cpp) obtains the five orthogonal idempotents at 41 by enumerating elements fixed by Frobenius, retaining the minimal nonzero idempotents in the augmentation-zero component. Their products, sum, reversal and orders are checked directly.

## Exact tests and independent replay

For each word, its symbol multiplicities $n_i$ determine the only possible index through $(p-1)\lambda=\sum n_i(n_i-1)$. If this is integral and has the right residue for the seed, test its integer Hamming agreements at $1,\ldots,(p-1)/2$. The other lags follow by reversal. The [Python checker](hopping_constant_check.py) verifies every stage count, checks every surviving word at **all** nonzero shifts, and expands all common affine maps and all six symbol permutations. This directly verifies the orbit sizes in the table.

| Period | Candidates from both signs | Surviving records before orbit normalization |
|---:|---:|---:|
| 5 | 2 | 2 |
| 17 | 26 | 2 |
| 29 | 5,900 | 6 |
| 41 | 90,424,352 | 10 |
| 53 | 922,302,560 | 6 |

A [separate implementation](hopping_constant_review.cpp) reproduced the full 53 census and checked the 17 case by direct digit enumeration. Its [review](hopping-constant-review.md) includes the last two failures in the constant-18 target. For the order-53 row one may take the four cosets $C_i=2^i\langle2^4\rangle$. The nonsingleton partition is $C_0,\{0\}\cup C_1,C_2\cup C_3$ up to the stated equivalence. This period-53 construction is an instance of Wang and Wang's quartic construction. The [prior-art note](hopping-prior-art.md) gives the theorem and precise equivalence, traces the other known examples, and distinguishes the complete finite census from the existence of its positive cases.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -pthread hopping_constant.cpp -o "$D/large"
c++ -O3 -std=c++17 -pthread hopping_small_census.cpp -o "$D/small"
for p in 5 29 41; do "$D/small" "$p" > "$D/$p" || exit 1; done
for p in 17 53; do "$D/large" "$p" 4 --census > "$D/$p" || exit 1; done
for p in 5 17 29 41 53; do python3 -IB hopping_constant_check.py "$p" "$D/$p" || exit 1; done
~~~

These classifications concern precisely the five lengths and the specified equivalence. No claim about a general nonexistence theorem or first publication follows from the computation.
