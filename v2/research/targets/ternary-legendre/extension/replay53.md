# Coverage of the single-reflection exclusion at length 53

<!-- digest -->
**A length-53 ternary Legendre pair would have two words with trivial affine stabilizers.** This includes simultaneous permutations of the symbols. The [reflection reduction](README.md) and the [conjugate-reflection exclusion](conjugate.md) leave just one ordinary reflection against an arbitrary mate. The [ideal and binary argument](split53.md) excludes that case here. Pairs with two asymmetric words remain open in this work. These are local calculations pending independent review.
<!-- /digest -->

## What is counted

Each row up to and including the character test counts normalized assignments for the first word. Distinct assignments can have the same profile or the same spectral norm. We keep duplicates in order. After the character test every surviving assignment has just one phase pattern modulo inversion. A binary indicator must be the set of positions assigned to one symbol.

| Test | Removed at this stage | Remaining |
|---|---:|---:|
| [Anchored assignments](README.md#exhausting-the-ordinary-reflections) | | 1,461,395,650 |
| Spectral bound on the 17-set | 1,165,591,570 | 295,804,080 |
| Bounds using all three sets | 294,549,958 | 1,254,122 |
| [Norm range](prime.md#exact-replay-at-53) | 211,286 | 1,042,836 |
| Inert parity through 50,000 | 197,722 | 845,114 |
| Forced valuations after full factorization | 350,652 | 494,462 |
| Initial upper bound on the common ideal | 49,190 | 445,272 |
| No eligible split prime | 189,857 | 255,415 |
| Initial lower bound on the phase denominator | 19,449 | 235,966 |
| Refined bounds and local valuations | 26,919 | 209,047 |
| [Character obstruction](character53.md) | 208,942 | 105 |
| No binary indicator of weight 17 | 73 | 32 |
| No partition with the required matches | 32 | **0** |

The [earlier partial factorization](prime.md) used a separate final test on the 845,114 norms. Its 15,319 rejections are **not** subtracted here. All 845,114 enter the new factorization. The preliminary stage requires certificates for **213,248 distinct split primes**. All were found and checked. The 209,047 remaining assignments give 540,398 signed patterns after identifying inverses. The [105 records](survivors53.jsonl) contain, in order, the one-based row in the 845,114-row stream, the 26 profile entries, and the surviving lists of signed triples.

## Replay the last stage

Work in this directory. The commands use Python 3.12 in an environment with `python-flint==0.9.0` and a GCC or Clang C++17 compiler supporting 128-bit integers. The short replay consumes the included records. It does not certify that the input list is exhaustive.

```sh
python -B phase53.py
python -B binary53.py
```

The [phase controls](phase53.py) check 208 decimations, eight products and rejection of a corrupted vector. The [binary control](binary53.py) uses the phase of $1-X+X^3$. It must yield 753 indicators of weight 17, 1,458 of weight 18 and 10,672 partitions up to swapping the two equal-weight classes. Exactly one partition matches its pinned profile. All 105 actual phases were recovered and certified. A missing phase or an unexpected partition stops the run.

## Replay the coverage

First check the separate exclusions and the denominator minimum. Check the [spectral quotient calculation](height.md#exact-integer-controls) as well. The length-41 control requires a positive pair. The length-53 search requires no match between ordinary reflections.

```sh
D=$(mktemp -d)
c++ -std=c++17 -O3 reflect.cpp -o "$D/reflect"
python -IB reflect.py "$D/reflect" 41 53
c++ -std=c++17 -O3 conjugate.cpp -o "$D/conjugate"
python -IB conjugate.py "$D/conjugate" --length 53
c++ -std=c++17 -O3 order13.cpp -o "$D/order13"
"$D/order13"
python -B sharp53.py
```

Now recompute the norm and profile streams, factor every norm and generate the required half-system vectors. Keep the same temporary directory for all commands. New files are opened exclusively. The vector search dominates the computation. Adjust the worker count for local resources.

```sh
c++ -O3 -std=c++17 -DCHECK_MATE_NORMS -DEMIT_MATE_PROFILES reflect.cpp -o "$D/norm53"
python -B -c 'from reflect import parameters; print(parameters(53))' | "$D/norm53" > "$D/norms" 2> "$D/profiles"
python -B factor53.py "$D/norms" "$D/factors53" --jobs 6
python -B ideals53.py "$D" --primes "$D/qlist"
python -B jacobi53.py "$D/qlist" "$D/vectors53" --jobs 6
python -B ideals53.py "$D" --vectors "$D/vectors53" --survivors "$D/survivors53"
cmp "$D/survivors53" survivors53.jsonl
python -B binary53.py "$D/survivors53"
```

[The sieve](ideals53.py) pins the three ordered input streams and checks primality and exact reconstruction again. The vector search uses lattice reduction only to suggest certificates. Every vector is checked by integer identities. A missing certificate fails the coverage check. Different reductions may return different vectors with the same coefficient. The coefficient digest serializes the prime and coefficient in increasing prime order, separated by one ASCII space and terminated by a newline.

| Stream | SHA-256 |
|---|---|
| Ordered prime list | `c58ac7f984b8250acfe88347c61cf01c0f5a35a9da4b5cefb282d367162ccbab` |
| Verified coefficients | `f7ffe1e918db29f98c7812138638a78304c4070f478661c05b3676a907dd74e8` |
| Final 105 records | `0945e7d8c4427404baaff3c4a595adf2a54f1f6b021c0120f1bc529f77dda77e` |

A separate same-owner check recomputed all 105 real-field norms by determinants, checked the 268 split locations and reconstructed 603 patterns before the final character test on these rows. It also compared binary indicators on three sampled rows. This is a check on the last stages only. Independent reimplementation of the original enumeration, norm allocation and full certificate chain remains valuable.
