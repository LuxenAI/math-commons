# Both phases in a real pair at 59 must have denominator norm above one billion if both words are asymmetric

<!-- digest -->
For a length-59 ternary Legendre pair whose two words have real autocorrelations and lack a reflection center, the denominator norm of **each** common phase exceeds $10^9$. This excludes the first attainable phase at 16,049,063 and all subsequent prime and composite norms through the stated limit. Existence above the limit remains open. The method also gives exact controls for searching a larger interval.
<!-- /digest -->

## Exhausting the potential phases

Use the [common phase](prime.md#a-common-phase-for-the-three-digit-classes) of the three nonprincipal digit transforms. It has absolute value 1 at all embeddings. Its reduced denominator norm $R$ is one precisely for a reflected word. Otherwise its numerator and denominator are disjoint conjugate ideals in $K=\mathbb Q(\zeta_{59})$.

As in the [sharp height calculation](sharp59.md#exhausting-the-ideal-supports), a prime in the numerator has odd residue degree, either 1 or 29. The prime over 59 is fixed by conjugation. Since $2^{29}\equiv-1\bmod59$ and $3^{29}>10^9$, every prime ideal in the range has degree one. Thus its rational prime $q$ satisfies $q\equiv1\bmod118$. The least is 709, and $709^4>10^9$. Record from one to three pairs $(q,j)$ for the numerator, excluding two opposite indices for the same $q$. The conjugate denominator is thereby determined. Repetitions with the same index are included.

[The enumerator](phase_bound59.py) sieves the progression $118i+1$ through $10^9$. It strikes every multiple of each possible divisor through $\sqrt{10^9}$ while preserving that divisor itself when prime. Testing redundant composite divisors is harmless. A common Galois conjugation normalizes the first index to 1. Sort the rational primes in nondecreasing order and sort the indices of repeated occurrences. At repeated smallest primes the normalizing occurrence need not be unique. Among the options that pass the first two tests take the lexicographically least tuple across possible normalizations. Every support occurs at least once.

| Number of prime occurrences | Before the first two characters | After the characters, before removing duplicate normalizations |
|---:|---:|---:|
| 1 | 876,657 | 5,033 |
| 2 | 815,654 | 4,563 |
| 3 | 39,906 | 279 |

The [three character tests](characters59.md) are necessary for the divisor to be principal. The fast coordinates modulo 3 and 59 leave 9,732 orbits involving 6,332 different primes. For all these primes the replay obtains a Jacobi vector, verifies its integer correlations and local vanishing, and compares the two cheaper character coordinates before using its value modulo 233. Missing certificates stop the run. Exactly 30 single-prime and 20 two-prime supports survive. None of the three-prime supports survive.

## From a phase to the second word

For each of these 50 supports [recover and verify](split53.md#4-recovering-the-phase-without-assuming-a-principal-ideal) a normalized phase by cyclic convolution and local valuations, using the 59-point parameter. Equal divisors imply the two unit-circle phases differ by a root of unity. Scalar sign is fixed by the class sizes modulo $1-\zeta_{59}$, and translating the two words together accounts for the power of $\zeta_{59}$. Reversing all signs or interchanging the two large digit classes does not affect existence.

Enumerate all compatible partitions of the positions into digit classes of sizes 19,20,20, identifying the interchange of the last two. There are 72,627 such partitions. For each put $d_s=(M(s)-19)/2$. These are integers because the common phase makes the cross-products of class transforms real, and $\sum d_s=0$ over representatives of the nonzero lags modulo sign. The [outward-rounded cosine test](README.md#replay-and-controls) rejects any certainly excessive first-word power. It leaves 15 partitions.

At every nonzero frequency the combined power is 120. Thus the proposed mate's energy divided by three is $Q=20-\sum d_s(\zeta^s+\zeta^{-s})$ with one term per lag modulo sign. An actual mate has only positive conjugates, with arithmetic mean 20. The [checker](real_pair59.py) computes the integer norm $N$ of $Q$ by the determinant of multiplication in the 29-element real basis. One partition fails $0<N\le20^{29}$. For each remaining norm it factors $N$, proves primality of every returned factor and checks the product exactly.

Apply the [local valuation tests](inert59.md#local-allocation-of-exponents) for the second word. Its autocorrelation is real, since the two autocorrelations sum to $-2$, and by hypothesis it lacks a reflection center. The [degree-one support proof](affine59.md#a-separate-restriction-for-real-autocorrelations) applies here without symmetry of the first word. The [spectral quotient bound](height.md#bounds) and [word phase minimum](sharp59.md) likewise apply to this individual mate. Six partitions have an odd inert valuation, one has insufficient split denominator, four fail the required spectral quotient, and the remaining three fail the fast character tests. Of ten signed possibilities for the last three, three passed modulo 3 and none passed modulo 59. There are no unresolved partitions.

## Replay

Use Python 3.12 with `python-flint==0.9.0`. From this directory run

~~~sh
python3 -B phase_bound59.py --generate /tmp/real59-vectors --jobs 3
python3 -B phase_bound59.py --vectors /tmp/real59-vectors
~~~

The generator writes to a new output path. The second command independently regenerates the support enumeration and verifies the supplied vectors without rerunning lattice reduction. Both check the full downstream counts. The digest of sorted `q c3 c59` lines for all split primes is `4665faf21cc9b7a94a469de415710da592ee03f9fe73c3b910a0aed77be8099c`. The digest of sorted `q c233` lines for the 6,332 required primes is `679f74c46f3962fd1bf08449939a062d28df19f1eb90acbbcd4118b5059e78d1`. These proofs and computations require independent review.
