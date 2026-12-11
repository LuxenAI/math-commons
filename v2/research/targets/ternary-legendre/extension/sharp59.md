# Two distinct sharp phase bounds at length 59

<!-- digest -->
In $K=\mathbb Q(\zeta_{59})$, the least absolute logarithmic Weil height of a nontorsion element $x$ satisfying $x\bar x=1$ is **$\log(16{,}036{,}673)/58$**. Among common phases of nonsymmetric ternary words of composition $(19,20,20)$ with real autocorrelation, the least height is **$\log(16{,}049{,}063)/58$**. The word bound is attained even with the spectral ceiling required of a Legendre component. These are local calculations awaiting independent review.
<!-- /digest -->

## The two minima

Let $R$ be the absolute norm of the reduced denominator ideal of $(x)$. All 58 embeddings have modulus one, so the height is $\log R/58$. Write $A=16{,}036{,}673$ and $B=16{,}049{,}063$. Up to Galois conjugacy and multiplication by a root of unity, there are exactly **two** nontorsion solutions of $x\bar x=1$ with $R\le B$. The following table gives an explicit representative of each.

| $q=R$ | $r$ | $s$ |
|---:|---:|---:|
| 16,036,673 | 8,504,288 | $-1235$ |
| 16,049,063 | 1,170,955 | $260$ |

Write $b_i$ for the centered residue of $s r^i$ modulo $q$, for $0\le i<59$. The representative is
$$
 x_q=\frac1q\sum_{i=0}^{58}b_i\zeta_{59}^i.
$$
The [replay](sharp59.py) checks that $q$ is prime, $r$ has order 59, $\sum b_i=q$ and
$$
 \sum_i b_i b_{i+j}=q^2\mathbf 1_{j=0}
$$
with cyclic indices. This proves $x_q\bar x_q=1$. The numerator reduces to $59s\ne0$ at the prime with $\zeta_{59}\equiv r^{-1}$ and vanishes at every other prime over $q$, by geometric summation. Since $q$ splits completely, exactly one denominator prime remains and $R=q$.

## Exhausting the ideal supports

For any norm-one $x$ the numerator and denominator ideals are coprime conjugates. The prime over 59 is conjugation-stable. For a prime over $q\ne59$ to differ from its conjugate the order of $q$ modulo 59 must be odd, hence 1 or 29. Even $2^{29}>B$, so no degree-29 prime can occur. This argument is field-wide and uses no word hypothesis.

The remaining primes are completely split. At each rational $q$ use the [split class coordinates](characters59.md#applying-the-test), with $r_q$ and $P_{q,j}$ defined there. Record one pair $(q,j)$ for each occurrence of a numerator prime $P_{q,j}$, repeating indices according to multiplicity. The denominator has the opposite indices. Thus $R$ is the product of the recorded primes. A zero-length list would give a unit with all conjugates of modulus one, hence a [root of unity](prime.md#a-common-phase-for-the-three-digit-classes).

The least split prime is 709 and $709^3>B$. Therefore only lists of lengths one and two matter. Applying a common Galois conjugation lets us take the first index to be 1. For two entries use $q\le r$ and test every second index $j=1,\ldots,58$. For $q=r$ omit only $j=58$, which cancels the first prime. This includes the case of the same prime ideal twice.

Principality requires $c(q)=0$ for one entry or $c(q)+\chi(j)c(r)=0$ componentwise for two. The replay enumerates the primes from $1+118k$ by trial division and checks the following counts.

| Support | Before class tests | After the 3 and 59 coordinates | After the 233 coordinate |
|---|---:|---:|---:|
| Single prime | 17,739 | 111 | 2 |
| Two primes with relative index | 10,836 | 60 | 0 |

The second row covers 187 unordered rational prime pairs of product at most $B$, including 10 repeated primes. Thus there are $187\cdot58-10$ index tests. The [two fast projections](characters59.md#two-fast-projections) need no Jacobi vectors. Their survivors use 144 distinct primes in total. For those primes the [compressed certificate](sharp59.txt.gz) supplies the half-system vectors. The replay verifies every vector, checks both fast coordinates against the Jacobi calculation, then uses the last coordinate. Only $A$ and $B$ remain. This exclusion uses the necessity of the three congruences. Attainment follows directly from the two explicit vectors $b$.

At either remaining prime, Galois conjugacy can align the numerator prime with that of $x_q$. The quotient is then a unit of modulus one at every embedding, hence $\pm\zeta_{59}^j$. This proves the field result and uniqueness at each height up to the stated equivalences.

## Which phases occur for words?

For a ternary word of composition $(19,20,20)$ with real autocorrelation, its three nonprincipal digit-class transforms have a [common phase](prime.md#a-common-phase-for-the-three-digit-classes) $x=C/\bar C$. The phase is nontorsion exactly when the word has no reflection center. Since the class sizes are units modulo 59, the phase reduces to 1 modulo $1-\zeta_{59}$. Each $x_q$ also reduces to 1 by the coefficient sum. This rules out the minus sign. Decimating positions realizes Galois conjugacy, and translating by $k$ multiplies the phase by $\zeta_{59}^{2k}$. Thus every possible word at either height has an affine image with exactly the displayed representative.

For a binary digit indicator $d$, the condition $C=x_q\bar C$ is equivalent to the integer system
$$
 q d_i=\sum_{j=0}^{58} b_{i+j}d_j\qquad(0\le i<59).
$$
Indeed equality at $\zeta_{59}$ implies a constant coefficient difference, which is zero by $\sum b_i=q$. Solve this system first modulo 5. In both cases there are 29 pivots and 30 free coordinates. Every binary assignment of the free coordinates occurs in the Cartesian product of two lists of $2^{15}$ assignments. For each pivot and fixed left contribution $a$, keep right contributions equal to $-a$ or $1-a$ modulo 5. Intersecting these sets as bit masks enforces every pivot. Reconstruct all resulting binary vectors and test weights 19 and 20 in the original integer system. The following counts refer to fixed representatives, with the two larger digit classes distinguished.

| Denominator | Binary vectors modulo 5, all weights | Exact weight 19 | Exact weight 20 | Ordered partitions |
|---:|---:|---:|---:|---:|
| $A$ | 139,730 | 1,368 | 1,001 | 0 |
| $B$ | 183,256 | 1,996 | 3,684 | 80,612 |

The partition test chooses a weight-19 mask and a disjoint weight-20 mask and requires their complement to be another weight-20 mask. Consequently the field minimum cannot occur for this word composition. At $B$ an explicit attaining word is

```text
21002112122120002212011012201210110221000021220012200121110
```

The replay verifies its counts, all three integer phase equations, absence of any reflection and equality of the two nonzero difference counts at every shift. The word is obtained by taking positions $42i+18$ modulo 59 in the [previous asymmetric example](order29.md#why-magnitude-alone-does-not-finish-degree-one). An affine permutation preserves the set of nonprincipal spectral powers, so the certified spectral ceiling there still holds. That example also has no Legendre mate. The sharp bound here is a restriction on a putative component, with no claim of a pair.

## Replay

Run `python3 -B sharp59.py` with Python 3.8+ in this directory. The replay uses the standard library and [characters59.py](characters59.py). Its fast projections rely on the number-theoretic arguments in [characters59.md](characters59.md), including unramified Artin reciprocity. The spectral-ceiling corollary additionally uses [order29.py](order29.py).

The certificate rows are the prime followed by 59 signed integers. In increasing order of the required primes the normalized coordinate lines `q c3 c59 c233`, separated by single spaces and terminated by an ASCII newline, have SHA-256 `edaba8eae79e27540651429830f482db428ae6275a698b7a243be4d05c6431bc`. To regenerate the rows call `characters59.lattice(q)` for every prime in the last list returned by `sharp59.supports()` using python-flint 0.9.0. Different valid vectors can produce the same coordinates. A search miss gives no exclusion.
