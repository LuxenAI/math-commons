# One ordinary reflection against an arbitrary partner at length 59

<!-- digest -->
The [first-word enumeration](README.md) is complete. It gives 11,396,250 normalized assignments after the power bounds. The real norm removes all but 7,420,209 of them. Here we pin a **partial** replay of the first 1,835,008 retained rows. Their 26 final phase patterns yield no partner. The remaining rows require their own tests. The proof does not cover two asymmetric words.
<!-- /digest -->

## What is computed

A symmetric first word $X$ would force its mate $Y$ to have real autocorrelation. The [two-reflection search](README.md#comparing-complete-profiles) already rules out an ordinary reflection on both words, so the [common phase](prime.md#a-common-phase-for-the-three-digit-classes) of the three digit classes of $Y$ would have to be nontorsion. Write $s_i=2^i\bmod59$ for $0\le i<29$. With $m_X$ the match count of $X$, use
$$
 d_i=(m_X(s_i)-19)/2,\qquad Q=20-\sum_i d_i(\zeta^{s_i}+\zeta^{-s_i}),
 \qquad N=\mathrm{Norm}_{K^+/\mathbb Q}(Q).
$$
Each real embedding has positive value for a feasible partner. The mean is 20, so $0<N\le20^{29}$. The [residue argument](inert59.md) forces all prime divisors to be $\pm1\bmod59$, with even rational valuations at $q\equiv-1\bmod177$.

[The norm code](prime59.hpp) multiplies the 29 evaluations over four prime fields, checking the primes and roots. Each modulus is less than $2^{32}$, so field products fit in 64 unsigned bits and the product of the four moduli fits in 128. The linear evaluation sums have magnitude below $20+29\cdot 20\cdot2^{32}$. The four-modulus product exceeds $20^{29}$. Therefore a feasible norm is recovered exactly by Chinese remaindering. The code makes no inference from a residue inside the permitted interval other than retaining it. It also checks $N\equiv1\bmod59$ and rejects odd valuations at the 40 primes $q\equiv-1\bmod177$ through 50,000.

| Stage | Rows removed | Rows left |
|---|---:|---:|
| Both spectral bounds passed | | 11,396,250 |
| Positive norm range | 2,498,738 | 8,897,512 |
| Small inert primes | 1,477,303 | 7,420,209 |

Each output row is the high and low 64-bit limbs of $N$, then the 29 signed $d_i$. The first row has index 1. The coverage footers belong to the digest. Exact duplicates are retained. [Factorization](factor59.py) divides the stream into consecutive blocks of 32,768 rows, starting with block 0. The last block may be short. Each prime factor is checked with FLINT's proven primality test, and their product must reproduce the norm. The [Lucas accelerator](inert59.md#a-bounded-factor-search-for-either-sign) is optional. No probable-prime decision or unsuccessful split can reject a profile.

## From a factored norm to a ternary partition

Let $M$ be the norm of the common ideal of the three digit transforms and $R$ the reduced denominator norm of their phase. Use $N/M\ge646{,}016{,}307$ from [the quotient bound](height.md) and $R\ge16{,}049{,}063$ from [the word minimum](sharp59.md). The [four residue classes](inert59.md#local-allocation-of-exponents) force the full part $M_0$ of $N$ supported at $q\equiv2\bmod3$ into $M$. Only primes split in $K$ can contribute to $R$. An unforced split prime can contribute only if $q M_0\cdot646{,}016{,}307\le N$.

[The first sieve](ideals59.py) repeats the [localization argument at 53](split53.md#3-localizing-the-split-primes) with $59$ in place of $53$, 29 real embeddings and constant term 20. It checks that the local exponents above each eligible split prime sum to its exact rational valuation. At a conjugate pair with real exponent $e_j$, the signed exponent $t$ varies from $-e_j$ to $e_j$, in steps of two for forced primes and one otherwise. Reverse $Y$ if needed so the first nonzero exponent is positive. For each list enforce
$$
 R=\prod q^{|t|}\ge16{,}049{,}063,
 \qquad N\ge646{,}016{,}307\,M_0\prod_{q\nmid M_0} q^{|t|}.
$$

Test [the two fast class coordinates](characters59.md#two-fast-projections) and then [the third coordinate](jacobi59.py) using checked half-system vectors. A missed vector leaves the row unresolved. The resulting phase list has one record per surviving input row with the index, profile and all surviving signed patterns. [The exact phase recovery and binary argument](split53.md#4-recovering-the-phase-without-assuming-a-principal-ideal) apply with length 59. The symmetric matrix now has positive eigenspace dimension 30. Fixing the weight leaves 29 free bits, split into 15 and 14. The two weights are 19 and 20. A partition must produce $19-2d_i$ matches at every indicated lag. [The final program](binary59.py) checks the two sharp examples first and fails on either a missing certificate or an unexpected possible mate.

## A reproducible prefix

The first 56 blocks, indices 1 through 1,835,008 inclusive, gave the following results. The units change from assignments to signed patterns only where indicated.

| Test | Count |
|---|---:|
| Odd inert valuation after full factorization | 654,808 |
| Forced common ideal too large | 371,687 |
| No eligible split prime | 234,688 |
| Eligible product too small | 150,520 |
| Assignments removed by the first two class coordinates | 416,623 |
| Assignments left | 6,682 |
| Signed patterns before class tests | 1,217,378 |
| Patterns after the coordinate modulo 3 | 405,565 |
| Patterns after the coordinate modulo 59 | 6,779 |
| Distinct primes with verified vectors | 8,319 |
| Patterns after the coordinate modulo 233 | 26 |
| Missing weight-19 class | 18 |
| No matching partition | 8 |
| Possible mates in the prefix | **0** |

The [26 surviving patterns](prefix59.jsonl) suffice to replay the final step. The order of the input matters. The prefix was selected in enumeration order. These counts yield no probability of a pair elsewhere. A separate same-owner check reconstructed all 26 norms by determinants, checked 81 local split places and 159 signed patterns, and evaluated 52 Jacobi vectors with the other auxiliary field. This checks the end of the prefix computation only.

## Replay

Use Python 3.12 with `python-flint==0.9.0` and a C++17 compiler with GCC or Clang extensions for 128-bit arithmetic. Run in this directory. The first two checks use only the Python standard library. The third checks the supplied prefix file. The fourth is a set of [negative controls](coverage59.py) for missing counters, invalid digests, changed counts, duplicate ranges and synthetic all-grid claims.

```sh
python -B sharp59.py
python -IB order29.py
python -B binary59.py
python -B coverage59.py
```

To regenerate the prefix, first reproduce the [reflection comparison](README.md#replay-and-controls) at 59 and the [integer height controls](height.md#exact-integer-controls). Then use a fresh directory. The grid is about 780 MB. Additional working space is required for factors and vectors.

```sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -DCHECK_MATE_59 reflect.cpp -o "$D/grid"
python -B -c 'from reflect import parameters; print(parameters(59))' | "$D/grid" > "$D/full59"
c++ -O3 -std=c++17 lucas59.cpp -o "$D/lucas59"
python -B factor59.py "$D/full59" "$D/factors" --lucas "$D/lucas59" --jobs 6 --blocks 56
python -B ideals59.py "$D/full59" "$D/factors" "$D/first" --blocks 56
python -B jacobi59.py "$D/first" --partial --generate "$D/vectors" --jobs 4
python -B jacobi59.py "$D/first" --partial --vectors "$D/vectors" --survivors "$D/out"
cmp "$D/out" prefix59.jsonl
python -B binary59.py --partial "$D/out"
```

| Stream | SHA-256 |
|---|---|
| Complete grid including footers | `9c981771a1e89bfda6d179ae25918a18bf1791a76c4954fa9a97e4b0a3ace25c` |
| Verified coordinates in the prefix | `a5f6562bb3220f40c1f42e8dffeb7b3cf2144b7c8299c64474ee9ba895ff3a90` |
| Surviving prefix records | `822d0ccf2537d12004d852f7f94c9ed93e588ab0f01970127a5e6d4dfe164a12` |

For new intervals, both factorization and the first sieve accept `--start` and `--blocks` in units of 32,768 rows. The third-coordinate checker accepts consecutive first-sieve files, rejects gaps, overlaps and incomplete footers, and requires `--partial` for any proper subinterval. The 56-block combined stream is pinned by its candidate digest and both count tables, independent of how the blocks were grouped. Other partial files are exploratory. A well-formed footer alone cannot prove coverage. Always regenerate the first sieve from the pinned grid and certified factors. Until a full combined stream is pinned, the checker refuses an all-grid claim. Reuse vectors by passing earlier files to `--vectors` alongside `--generate`. Full coverage would require all 227 blocks, a final unabridged class check and a certified partition test on the entire final list.
