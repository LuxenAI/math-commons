# Spectral ceilings for individual asymmetric real words of length 53

<!-- digest -->
There are asymmetric balanced words whose powers lie below the Legendre-pair ceiling at every frequency. The example below has peak **105.103891 to six decimal places**. The required mate of that word is impossible by an odd prime valuation. Seven explicit words pass the ceiling and all seven can be ruled out individually. The larger [catalog](real53_all.md) and [distance calculation](real53-distance.md) address completeness separately.
<!-- /digest -->

## Exact power test

Let $M(s)$ be the agreement count at shift $s$ for a balanced real word. Then $C(s)=(3M(s)-53)/2$ is its integer autocorrelation. Write $d_s=(M(s)-17)/2$ at $1\le s\le26$. These integers sum to zero by counting the within-color pairs. At a primitive 53rd root $\zeta$, write $e_j=\zeta^j+\zeta^{-j}$. At a nonzero frequency $k$ the power is
$$
 P(k)=54+3\sum_{s=1}^{26}d_s e_{ks}.
$$
A mate would have power $108-P(k)>0$ at each such $k$. It is strictly positive because a nonconstant word on cube roots cannot vanish at a primitive 53rd root: the two cyclotomic fields of coprime conductors are linearly disjoint and $\Phi_{53}$ has degree 52 over $\mathbb Q(\omega)$.

The [integer checker](real53_power.py) recomputes all difference counts from the two masks. It starts with 26 disjoint intervals from the [real cyclotomic polynomial](reflect.py) and bisects using exact signs. At denominator $S$ each interval has width $1/S$, hence the error in a power computed with midpoint cosines is at most $3\sum|d_s|/(2S)$. All 26 frequencies up to sign are tested. If intervals overlap during a comparison, the checker refines them. The $e_j$ are a rational basis: a dependence would give a degree-at-most-52 rational polynomial divisible by $\Phi_{53}$ but with zero constant coefficient, forcing every coefficient to vanish. Thus equality of two peak values is recognized by equality of the corresponding coefficient lists up to a frequency permutation. The strictly positive gap used for the ceiling can also be tested directly. No floating-point calculation is needed.

## A word passing the ceiling can still fail

Number positions from zero and encode a color class $S$ by $\sum_{s\in S}2^s$. Take the masks $E=2886254533616982$, $F=4787898285562537$ and assign the remaining positions to $G$. The classes have sizes 17, 18, 18 and the word has real autocorrelation. Its peak occurs at frequencies $\pm13$ and lies strictly between
$$
 \frac{14445368829492}{137438953472}
 \quad\hbox{and}\quad
 \frac{14445368829696}{137438953472}.
$$
In particular the required mate would have a positive spectrum at all nonzero frequencies. Its reduced energy would be $Q'=18-\sum_s d_s e_s$. Multiplication by $Q'$ on the real cyclotomic field gives
$$
 \operatorname{Norm}(Q')=255915072193219341173969220283.
$$
The prime $q=406340717$ is $-1\bmod159$ and divides this integer exactly once.

Here is the obstruction. A mate would be real since the sum of the two autocorrelations is real at every shift. At a primitive root the class transforms $E',F'$ of that mate have real ratio $t=F'/E'$. Its reduced power is $E'\bar E'(1+t+t^2)$. At a prime above $q$, the residue field of the real cyclotomic field is $\mathbb F_q$ and the quadratic extension to the full cyclotomic field is inert and unramified, since $q=-1\bmod53$. Conjugation therefore preserves the valuation. The first factor has even valuation. When $t$ is integral, the second factor is a unit since $\mathbb F_q$ contains no nontrivial cube root of unity. When $v(t)<0$, that factor has valuation $2v(t)$. Thus every real prime above $q$ would give even valuation and so would the rational norm. The computed odd valuation is a contradiction, even allowing a mate with no positional symmetry.

## Seven individual certificates

The [deposited arithmetic](real53-first-norms.json) gives masks, complement norms, certified prime factors and any final character allocation for seven words found in the first part of the word search. Five impossible valuations exclude five words. One has no admissible signed divisor for a nonsymmetric mate. The last has a single surviving signed divisor and nonzero character value 1,946 modulo 4,889. These latter tests use the [general real-mate ideal conditions](split53.md); the [reflection exclusion](replay53.md) separately covers symmetric mates. Here the word list is the input. This seven-word result is independent of any assertion that the list exhausts the possibilities.

Run `python3 -IB real53_power.py --selftest` and `python3 -B real53_mate_norm.py --simple` for the integer comparisons and odd-valuation example. For the seven full factorizations and divisor tests use [the checker](real53_mate_norm.py) with Python 3.12 and python-flint. For a new catalog, supply its actual word files in the second command.

~~~sh
python3 -B real53_mate_norm.py --examples --json /tmp/seven-norms.json
python3 -IB real53_power.py /path/to/catalog/*.words --json /tmp/powers.json
python3 -B real53_mate_norm.py --spectra /tmp/powers.json --json /tmp/norms.json
~~~

A [larger frozen snapshot](real53-snapshot.json) pins the first 86,333 rows used across the eight shard files by length and SHA-256. Of these words, 29 pass the power ceiling. Exact mate arithmetic rejects all 29. There are 19 forced valuations, four cases with no eligible split prime, two without an admissible signed divisor and four with a nonzero character for every admissible choice. The receipt includes the class masks, reduced spectra, factorizations and character values. To reconstruct the input from a longer run, take the first recorded number of bytes in each named shard and check its SHA-256 before running the two catalog commands above. The least observed peak is between 95.7 and 95.9, attained at frequencies $\pm26$ for the masks in the receipt. These are conclusions for the supplied prefixes.

An unresolved character allocation remains unresolved in the output. A complete input-word count requires its own authenticated [coverage receipt](real53-coverage.md).
