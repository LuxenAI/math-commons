# The phase denominator of a real pair at length 53 exceeds 317,292,557

<!-- digest -->
For two nonsymmetric length-53 words with real autocorrelations forming a ternary Legendre pair, each common phase has reduced denominator norm $R>317{,}292{,}557$. The [composite calculation](real-pair.md#a-bounded-exclusion-without-reflection-assumptions-on-the-mate-search) handles composite norms and the least attainable prime. This calculation exhausts the remaining single primes. Only 56 prime phases pass the initial class test, and none has a suitable partner.
<!-- /digest -->

Put $A=2{,}965{,}351$ and $B=107A$. The [field height minimum](sharp53.md) and [earlier calculation](real-pair.md) leave exactly the possibility $A<q\le B$ with $q$ a prime. The residue degree of a denominator prime in this case is one. Equivalently $q\equiv1\bmod106$. Galois conjugacy lets us put the numerator prime at index 1 while decimating both words simultaneously. The [character](character53.md) must vanish at $q$.

[The checker](singles53.py) sieves this arithmetic progression, striking all possible divisors through $\sqrt B$. It retains 325,294 primes. All but one are checked against the standard auxiliary field, with a verified half-system vector for every prime. For $q=15{,}028{,}787$, equal to the characteristic of that field, the checker supplies the 53 coefficients explicitly and uses the same character lemma over $\mathbb F_{321305081}$. It verifies the new prime, the orders 53 and 4,889 of the respective roots, the cyclic autocorrelations and the vanishing indices. The resulting unscaled character is 2,830 modulo 4,889, excluding this prime. No comparison of the two scales is needed. For the 325,293 standard primes the digest of the sorted `prime coefficient` lines is `64e28064b599ee1eb8c83e918c1c20f2027fb1307d7dab32e155d04be0edd744`.

There are 56 zero coefficients. For each of those primes the [phase and binary search](real_pair.py) reconstructs and checks the normalized phase. It enumerates 16,719 unordered partitions with the required digit-class counts and tests the first word's spectral ceiling with certified cosine intervals. Ten partitions survive. The proposed mate is necessarily real and nonsymmetric under the hypotheses.

| Reason for rejection after the spectral test | Partitions |
|---|---:|
| Nonpositive spectral norm | 1 |
| An inert prime occurs to odd order | 4 |
| No split denominator prime | 1 |
| Full valuation test on a nonsquarefree norm | 1 |
| Character fails for all signed allocations | 3 |
| Unresolved | **0** |

In the repeated case the norm is $4{,}984{,}927{,}802{,}631{,}983{,}848{,}735{,}485{,}602{,}737$, with factorization $107^2\cdot71549\cdot6085380648876511616237$. The checker applies the [full valuation and spectral quotient tests](split53.md) before taking class coordinates. In this factorization $71549\equiv-1\bmod53$ and $71549\equiv2\bmod3$ has exponent one, contradicting the even-valuation requirement. The character rejects three signed patterns in the other cases. The composite proof and this calculation now cover every integer denominator norm through $B$. This is a lower bound for members of such a pair. The [sharp word minimum](sharp53.md) for one individual word remains $A$.

## Replay

Use Python 3.12 and `python-flint==0.9.0` in this directory. For a clean run use new output paths and execute

~~~sh
python3 -B singles53.py --primes /tmp/prime-phase-list
python3 -B jacobi53.py /tmp/prime-phase-list /tmp/prime-phase-vectors --jobs 4
python3 -B singles53.py --vectors /tmp/prime-phase-vectors
~~~

The generator is heuristic but an uncertified or missing vector stops the final check. Existing vector files may be supplied with `--vectors` in the first and last commands to reuse overlapping records. In the reported run 39,755 prime certificates were reused and 285,538 were generated. The counts and digest are independent of how the vectors were obtained.
