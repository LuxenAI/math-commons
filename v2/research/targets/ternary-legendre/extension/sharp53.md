# The least height on the unit circle in the 53rd cyclotomic field

<!-- digest -->
For $x\in\mathbb Q(\zeta_{53})$ with $x\bar x=1$ and $x$ not a root of unity, the smallest absolute logarithmic Weil height is **$\log(2{,}965{,}351)/52$**. Up to a root of unity and Galois conjugacy the unique minimizer is $(1-\zeta+\zeta^3)/(1-\bar\zeta+\bar\zeta^3)$. A ternary word of counts $(17,18,18)$ attains this minimum as its common phase. The finite certificate is checked by [standard Python](sharp53.py). This is a local result awaiting review.
<!-- /digest -->

## Why this minimum arises

Write $K=\mathbb Q(\zeta)$, $\zeta=\zeta_{53}$. Let $R$ be the norm of the denominator ideal of $(x)$ after cancellation. At the archimedean places all conjugates have modulus one, so the absolute logarithmic Weil height is exactly $\log(R)/52$ by its local definition. The question is to minimize $R$.

A [real-autocorrelation ternary word](prime.md#a-common-phase-for-the-three-digit-classes) has a common phase for its three class transforms. That phase satisfies $x\bar x=1$. If the word has no reflection symmetry then the phase is nontorsion. This lets a field-wide lower bound rule out possible partners in a sequence search.

## A lower bound with complete prime coverage

Suppose $R\le B=2{,}965{,}351$. The numerator and denominator of $(x)$ are coprime conjugate ideals. A prime fixed by conjugation cannot occur. The prime over 53 is fixed. At any other rational prime $q$, the order of $q$ modulo 53 must be odd for conjugate primes to be distinct. The only such orders are 1 and 13. Order 13 would require $q^{13}\le B$, excluding $q\ge5$, and neither 2 nor 3 has that order. Thus all the primes in the divisor are split, and the auxiliary prime in the [finite character test](character53.md) exceeds $B$.

Represent the denominator norm as a list of rational primes repeated with multiplicity. For each occurrence choose the index $j$ on the **numerator** side of the corresponding conjugate pair. No two entries for the same prime use opposite indices, by cancellation. The character test says the sum of $c(q)\chi(j)$ over this list is zero. Simultaneous multiplication of all indices by a unit modulo 53 preserves this condition, so fix the first index to 1. A list of length zero gives a norm-one unit and hence a root of unity.

The [certificate](sharp53.txt.gz) contains one row per split prime $q\le B$, consisting of $q$ followed by 53 signed integers. The [verifier](sharp53.py) independently enumerates the primes by trial division, checks every generator and obtains the following alternatives.

| Number of entries | Exhaustive check |
|---:|---|
| 1 | Exactly one of the 4,110 coefficients vanishes, at $q=B$. |
| 2 | There are 67 unordered prime pairs of product at most $B$, repetitions allowed. Testing all 52 relative indices leaves only opposite indices of the same prime, already cancelled. |
| 3 | The two least split primes are 107 and 743. Since $107^2\cdot743>B$, all three must be 107. None of the $52^2$ sums $1+\chi(i)+\chi(j)$ vanishes. |
| 4 or more | $107^4>B$. |

## Attainment and uniqueness

Let $f(X)=1-X+X^3$. The norm of $f(\zeta)$ is $B$. The replay checks the determinant of $1-X^{53}$ on $\mathbb Z[X]/(f)$ in the basis $1,X,X^2$. This is the product of $f$ on all 53rd roots by the resultant identity, and $f(1)=1$. Since $B$ is prime and splits, $(f(\zeta))$ is a prime ideal distinct from its conjugate. The phase $f(\zeta)/\overline{f(\zeta)}$ therefore has $R=B$.

Every minimum has exactly one numerator prime over $B$ with exponent one. Galois conjugation carries that prime to any other prime above $B$. After such a conjugation the quotient of two minimizers is a unit with every conjugate of modulus one, hence a root of unity.

The word
```text
10010112010221100200222122101110012112220220010201122
```
has no reflection center and has real autocorrelation at all shifts. For each class indicator $C$, direct cyclic multiplication gives $C\bar f=X^3 f\bar C$, where the bar reverses exponents. Its phase is the minimizer times $\zeta^3$. This example is used only to show sharpness for words. No Legendre partner is asserted.

## Replay and prior work

Run `python3 -B sharp53.py` in this directory with Python 3.9 or later. The coefficient list in increasing prime order has SHA-256 `cb4cae9001655902fc5230241eb1bcc5fa86520d24a84979875476189b402211`, using ASCII rows `q c(q)` terminated by a newline. Regeneration via [lattice reduction](short53.py) may choose different vectors with the same coefficients.

[Amoroso and Dvornicich](https://www.sciencedirect.com/science/article/pii/S0022314X99924514) and [Ishak, Mossinghoff, Pinner and Wiles](https://www.math.ksu.edu/~pinner/RevisedAmoroso.pdf) study lower bounds across abelian extensions. A targeted search for an exact minimum at conductor 53, the integer 2965351 and small points in cyclotomic fields did not locate this calculation. It did not exhaust class-group tables or unpublished computations. Priority remains open. This result concerns only norm-one elements in the specified field, with no assertion of a global minimum over all abelian extensions.
