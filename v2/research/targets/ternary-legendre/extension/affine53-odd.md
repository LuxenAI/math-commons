# The remaining odd spectral norms at length 53

<!-- digest -->
For a pair of affine copies at 53, the only remaining slope is $\pm23$ and the real energy norm must be odd. The full bounded grid has 42,446,601 profiles. The completed word tests imply **$2\le\max_i|d_i|\le4$ and $\sum_i d_i^2\ge9$**. Both inequalities are necessary. This spectral route has not exhausted the middle of the grid. The [complete independent route over words](affine53-words.md) subsequently excluded all affine copies at 53.
<!-- /digest -->

## Which integers are candidates?

Use the [order-four reduction](real-pair.md#decimations), [coefficient and residue bounds](affine53-norm.md) and [even-norm exclusion](affine53-even.md). With $h_i=2^i\bmod53$, put $d_i=(M(h_i)-17)/2$ where $M$ counts agreements. The full 26-coordinate list is $(d,-d)$. For the 13 chosen embeddings the energy has form $18+D$ with
$$
 D=\sum_{i=0}^{12}d_i(e_{h_i}-e_{23h_i}),\qquad e_j=\zeta^j+\zeta^{-j}.
$$
We require $\sum d_i^2\le79$, at least one odd $d_i$ and $|D|<18$ in every embedding. Decimation lets us take the lexicographically greatest of the 26 signed rotations of $d$. In particular $d_0=\max_i|d_i|>0$.

The [C++ enumerator](affine53_odd.cpp) tries integer coordinates under this squared-sum budget. Each cosine coefficient $e_j$ has a certified approximation with denominator 256 and error below $1/512$ by [root isolation](reflect.py). Each difference of two coefficients has error below $1/256$. If $T$ is a row of the integer difference matrix, a feasible profile therefore satisfies
$$
 |T\cdot d|-\|d\|_1 <18\cdot256.
$$
The code prunes a partial sum only when its remaining Cauchy–Schwarz allowance and an upper bound on the total one-norm cannot bring it below the strict threshold. Prefix comparisons discard a branch only when a signed shift has already exceeded the proposed maximal prefix. At the last coordinate a table tests both signs of each of the thirteen inequalities, accounting for the absolute value of that last digit. The complete vector is checked for maximality, including ties under rotations. Fixing the first coordinate merely bounds all subsequent ones. Disjoint slice options partition the first three coordinates.

## Full grid and initial norms

The complete rounded grid contains **42,446,601** profiles. Their counts by the largest absolute coefficient are

| Largest absolute coefficient | 1 | 2 | 3 | 4 | 5 | 6 | 7 or 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Profiles | 60,731 | 11,810,215 | 25,359,299 | 4,996,944 | 218,648 | 764 | 0 |

The [independent checker](affine53_audit.cpp) uses a different generator. For this check put $z_i=(-1)^i d_i$. Because 13 is odd, signed rotations become ordinary rotations of $z$ together with an overall sign. A separate necklace count gave 29,176,004 representatives with only one sign attaining the maximal magnitude and 26,541,194 with both signs, counted as described by that normalization. Weighting the latter by one half gives 42,446,601. A direct pass through the main stream checked signed maximality, strict lexicographic ordering, parity, the squared bound and all spectral dot products. In 119,087 profile-frequency pairs the left side was exactly the last allowed integer 4607.

Write $N=\mathrm{Norm}_{K^+/\mathbb Q}(18-D)$, which is also the norm of $18+D$. The [norm filter](affine53_norms.cpp) pairs conjugate energy factors, so each of four finite fields requires only 13 evaluations of $324-D^2$. The constants, moduli and 128-bit reconstruction use the [checked CRT](prime.hpp). A known feasible $N$ lies in $(0,18^{26}]$, smaller than the CRT modulus. Consequently discarding a residue outside that range cannot discard a feasible word. We also require $N\equiv-1\bmod53$ and $N\equiv7\bmod12$ by the [quadratic norm condition](real-pair.md#decimations) and oddness. An odd valuation at a prime $q\equiv-1\bmod159$ is impossible. The fast filter tests these primes through 50,000.

| Full-grid stage | Removed | Remaining |
|---|---:|---:|
| Rounded spectral grid | | 42,446,601 |
| Norm outside the permitted range | 1,750,806 | 40,695,795 |
| Norm congruences | 23 | 40,695,772 |
| Odd valuation at a small inert prime | 7,724,770 | 32,971,002 |

These last rows are candidates for further work. A row passing the norm filter supplies no witness.

## Completed small-norm-of-coefficients case

For $\sum d_i^2\le8$, the same enumerator leaves 37,425 profiles. The norm filter removes two outside range and 6,942 with a forbidden odd valuation, leaving 30,481. The [direct first sieve](affine53_sieve.py) proves the prime factors of each norm and verifies their product. The [single-word phase constraints](split53.md) apply to the proposed word with profile $-d$. The sign reversal is realized by the multiplier $23$. The mate is a decimation, so the [residue condition](real-pair.md#decimations) also requires $R\equiv1\bmod3$. Use the previously established $R>317{,}292{,}557$ for these real pairs and $N/M\ge79{,}220{,}757$ for the common ideal norm $M$.

Only primes $q\equiv1\bmod53$ can contribute to a phase divisor, by the [odd-prime support bound](affine53-norm.md). At $q\equiv2\bmod3$ the full part of $N$ lies in $M$. For a split prime with local valuation $v$, try all signed exponents $-v,\ldots,v$, in steps of two for a forced prime. All exponents at a particular prime are localized by lifting the corresponding roots. Reflection lets us keep positive sign at the first nonzero term. The product $R=\prod q^{|t|}$ uses the resulting signed terms. Including non-forced terms requires sufficient room in $M$ beyond its forced part. These conditions are necessary for every affine copy at 53.

| Test | Count |
|---|---:|
| Norms factored | 30,481 |
| Rejected by inert parity, common ideal bound or denominator bound | 13,156 + 1,544 + 8,549 |
| Profiles retaining at least one pattern | 7,232 |
| Signed patterns | 20,217 |
| Distinct primes requiring verified Jacobi vectors | 9,290 |
| Patterns passing the character modulo 4,889 | 6 |
| Missing a weight-17 indicator | 3 |
| No partition with required profile | 3 |

The [final checker](affine53_finish.py) verifies each vector before using its coefficient, constructs each remaining phase, checks the ideal valuations and solves the binary partition problem at weights 17,18,18. A lattice miss stops the computation. Any valid word reported by this program is checked against its $23$-decimation at all 52 nonzero shifts. For this interval no word was reported.

## Excluding maximum absolute coefficient 1, 5 and above

Selecting these extremes from the full norm stream gives 210,141 records. The [grouped sieve](affine53_strip.py) strips all odd prime powers through 317,292,557 in the four classes $1,107,52,158$ modulo 159. Denote their four products by $a,b,c,g$ in that order. The fourth is a square, as every constituent prime is inert and has even valuation. A denominator can use the first two groups and split primes in the residual. The common ideal contains $bg$, and its norm $M$ is at least $gR$. These give size checks before factoring the residual. When the residual is a certified prime, its class determines whether it can enter the denominator or must enter the common ideal. If it is an optional prime of class 1 with exponent one and $ab$ cannot reach the denominator bound, choosing it leaves at most $ac$ for $N/M$. Composite residuals proceed to [exact factorization and localization](affine53_group.py). Grouping may keep extra candidates where an inert valuation has not been localized. Such candidates receive the same final tests.

| Test | Remaining |
|---|---:|
| Norm records selected by their first coordinate | 210,141 |
| Grouped prime test | 74,482 |
| Profiles with a possible phase divisor | 44,135 |
| Signed phase patterns on those profiles | 109,028 |
| Character survivors from 49,051 certified prime vectors | 21 |
| No weight-17 indicator / no partition | 14 / 7 |
| Actual affine pairs | 0 |

The grouped and direct first sieves also agree on every profile and signed divisor on the cap-8 sample, where each is feasible to replay separately. Their row numbers differ because the first grouped step has already removed some records. Hashing the ordered profiles and directives without these row numbers gives the same stream. These two completed regions overlap and their counts should not be added.

A [quadratic norm test](angular53.md) and an [improved quotient bound](quotient.md) can precede the character computation. Replaying them on all 109,028 edge patterns removes 513 by the quotient and 75,800 more by the quadratic norm. The 32,715 patterns that pass occupy 14,748 profiles. The original edge proof above used every pattern, so its conclusion is independent of these extra filters.

## A second check and a larger completed interval

The [two characters modulo 53](angular53_kummer.md) test simultaneous sign choices in the cubic splitting field. The [separate review](angular53-kummer-review.md) checks the descent, local arithmetic and sign convention. On the full edge stream they eliminate 32,687 of the 32,715 patterns above. The remaining 28 patterns use 21 primes. None passes the independently established ordinary character modulo 4,889. This checks the edge exclusion by a different chain of necessary conditions.

The first grouped-prime pass has also finished on the whole grid. It retains **12,605,978** of the 32,971,002 norm records. The [16 interval receipts](affine53-grouped.json) pin the covering ranges and input and output digests. Run `python3 -IB affine53_group_receipt.py` to check their accounting. With the raw norm file and all grouped files `stripodd-0,stripodd-64,...,stripodd-960`, add `--files NORMFILE GROUP_DIRECTORY` to check their bytes.

The same method finishes the first **2,097,152** consecutive records of the 32,971,002-row whole-grid norm stream. They have SHA-256 `614aed5765dd0164eefca05b9255053e2e89ff1c2d4a25c7f54647d1cf514303`. The grouped sieve retains 861,991. The local factors allow 1,307,304 patterns across 485,469 profiles. The improved quotient excludes 4,922, the quadratic norm excludes 904,247 more, and the two angular characters exclude a further 397,771. The remaining 364 patterns on 175 profiles use 236 certified rational primes. None passes the ordinary character. This interval overlaps the earlier cases.

Starting with the full norm stream generated below, replay this interval using

~~~sh
python3 -B affine53_strip.py "$D/nall" "$D/prefixgroups" --start 0 --blocks 64 --jobs 4
python3 -B affine53_group.py "$D/prefixgroups" "$D/prefixfirst" --jobs 4
python3 -B affine53_angular_sieve.py "$D/prefixgroups" "$D/prefixfirst" "$D/prefixangular" --kummer --jobs 4
python3 -B affine53_finish.py "$D/prefixangular" "$D/prefixfinal" --generate "$D/prefixvectors" --jobs 4
~~~

The respective output hashes are `e8daeb45030dc2a0eef78da03f6f024a867745408ce2acc33cff43b3a6a96f71`, `50f5e7634c9d20c06faf9f78cde3e24e89a6c88c6fcacdab92e463c57e2bf7e8`, `a3cde5e35b4bba0dd98a80c8db3b770b8b7ce0b2e97e9c7bc6678276113f4f11` and SHA-256 of the empty string. A first-sieve reader accumulates exponents when its factoring backend returns the same prime in more than one entry, and verifies the product and primality before use. One regression case is $5293450553704169308693=8693^2\cdot763943\cdot91693499$.

## Reproducing the bounded proof

Use a new directory, Python 3.12 with `python-flint==0.9.0` and a C++17 compiler supporting 128-bit integers. From this directory run

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 affine53_odd.cpp -o "$D/profiles"
c++ -O3 -std=c++17 affine53_norms.cpp -o "$D/norms"
"$D/profiles" --cap 8 --binary "$D/c8"
"$D/norms" < "$D/c8" > "$D/n8"
python3 -B affine53_sieve.py "$D/n8" "$D/data" --jobs 4
python3 -B affine53_finish.py "$D/data" "$D/final" --generate "$D/vectors" --jobs 4
python3 -IB affine53_receipt.py cap8 "$D/c8" "$D/n8" "$D/data" "$D/final"
~~~

Randomness in lattice reduction cannot substitute for verification. Use `--vectors` to supply existing generators and `--generate` to compute any missing ones. The expected SHA-256 digests are

| Stream | Digest |
|---|---|
| Cap 8 profiles | `f0c25cf444e25ee1537321555570150a64952f1e1ac7d1f058632485c37860d9` |
| Cap 8 norm records | `92e1673d9287324ae507eb38c5b2daee07031b4d4f18cf6a76475ed157cc7385` |
| Cap 8 direct first sieve including its footer | `65f4e05fc84c02b7afa394913d9dbcaf62d029f14414761e756124a7e9f687ea` |
| Cap 8 final six records | `8c2a05f1d84268b7d143a08d85272aff69adaf388d622da6d24865ef98bbf20b` |
| Full profiles, same command without `--cap 8` | `8dbf2af3beeefcc0e5c3e4bdfb76e4b1db659537f98d5b39cdc1807d768205f4` |
| Full norm records | `6d59404ecf38d5d8f2916516370fd3e0f1a3cd991a1d96986030b115520303ce` |

The 13-byte profile format is signed, in coordinate order. The norm stage appends 16 bytes containing the unsigned CRT integer, least significant byte first. A partial slice or norm file is not sufficient evidence of full coverage. To reproduce the edge result, continue with

~~~sh
"$D/profiles" --binary "$D/all"
"$D/norms" < "$D/all" > "$D/nall"
python3 -IB affine53_receipt.py grid "$D/all" "$D/nall"
c++ -O3 -std=c++17 affine53_audit.cpp -o "$D/audit"
"$D/audit" count 79
"$D/audit" file 79 "$D/all"
python3 -IB affine53_receipt.py select-edge "$D/nall" "$D/edge"
python3 -B affine53_strip.py "$D/edge" "$D/groups" --jobs 4
python3 -B affine53_group.py "$D/groups" "$D/edgedata" --jobs 4
python3 -B affine53_finish.py "$D/edgedata" "$D/edgefinal" --vectors "$D/vectors" --generate "$D/edgevectors" --jobs 4
python3 -IB affine53_receipt.py edge "$D/edge" "$D/groups" "$D/edgedata" "$D/edgefinal"
~~~

The [pinned receipt](affine53_receipt.py) verifies the two whole-grid hashes and each byte stream used in the edge result. A filter accepting the full grid records its coverage separately from a word test accepting a subset.
