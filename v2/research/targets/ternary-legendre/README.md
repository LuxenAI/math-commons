# Ternary Legendre pairs and cyclic sequence design

<!-- digest -->
Two explicit pairs at **119 and 275** pass all 392 nonzero shifts by exact counting. The [data](../../../runs/ternary-legendre-119-275/20261210-010912-c549/work/cert/pairs.json) are sufficient to verify existence. The [harness result](../../../runs/ternary-legendre-119-275/20261210-010912-c549/RESULT.md) remains **unverified** because the author and checker used the same runtime. Independent review and priority are open.
<!-- /digest -->

## What was found

Compare two circular words with shifted copies of themselves. At every nonzero shift the pair must have exactly two fewer equal-symbol comparisons than each of the two other possible differences. For a primitive cube root $\omega$ this gives combined correlation $-2$, since $1+\omega+\omega^2=0$.

| Length | Paired difference counts at every nonzero shift | Construction and scope |
|---|---|---|
| 119 | 78, 80, 80 | [Two short factors](beyond/README.md) produce one word. Reading every third position gives its mate. |
| 275 | 182, 184, 184 | [Sixteen seeds](family/README.md) give a word with exactly 91 matches at every shift, attaining the optimal worst-case match count. Its conjugate is a mate. |

The [original question](https://arxiv.org/pdf/2611.31067v1#page=13) asks about every length congruent to 2 modulo 3. [Blackthorn's deposited census](https://doi.org/10.5281/zenodo.24992746) reports a computational disproof at 47, 50 and 56. Our [audit](census/README.md) covers every positive orbit and parts of the negative searches. The [offline receipt](census/bundle-receipt.json) checks 18 claims and 918 files. It leaves the full coverage of the production searches to review. The [prior-art search](screen.md) found earlier examples through 44 and a classical source for the 17-factor. It located no matching pair at 119 or 275. The searches were retrospective and indexing is incomplete.

## Proof map

* **119 and the product construction.** Suppose each word is an outer product in coprime cyclic coordinates except for one arbitrary column. The [mixed shifts](family/mixed-analytic.md) and [symbol counts](family/short-columns.md) force **at most 17 columns**. When the column count exceeds the row count by more than two, [only 7 by 17 works](family/wide.md). The exceptional columns are constant and all [784 normalized ordered products](family/product119.md) form one orbit. For 17 columns, [two integer checks](family/projection.md) exclude any other row count through **80 quadrillion**. A second row count $p=kd$ needs **at least six distinct primes**. At least [three divide $d$](family/interpolation.md), and if just two divide $k$ then [at least four divide $d$](family/k-ratio.md). A square-free row count needs [at least seven distinct primes](family/k-opposite-search.md). The last three candidates fail at row primes 7, 53 and 19. See the [remaining cases](family/seventeen.md).
* **275.** [Affine symmetries](family/symmetry.md) give at most 20 multiplier residues per component. If each has more than ten, exactly 40 normalized centered ordered pairs survive, even with independent symmetries. The proof uses [one-sided compression](family/noncyclic.md) and an [exhaustive comparison](family/search.py) of eight groups, totaling 5,857,280 word assignments.
* **35, 38 and 41.** [35](length35/README.md) and [41](beyond/README.md) reproduce known lengths. At [38](length38/README.md) we check a published pair and exclude every affine reindexing of a single word with arbitrary symbol permutation. A modular argument gives the latter obstruction also at $2p$ for primes $p\equiv31\pmod{36}$.
* **47 and 50.** The [census audit](census/README.md) rules out any recombination of 1,588 terminal words at 47. At 50 a [modulo-nine test](negative/README.md) rejects every lift of the 1,641,451 supplied parents. The same page gives explicit words attaining the smallest positive squared error with a correct midpoint. An error of 27 would require [at least one asymmetric folded row](negative/symmetry27.md).
* **53 and 59.** At 53, [both words must have trivial affine stabilizers](extension/replay53.md), even allowing symbol permutations. Of 540,398 possible phase patterns, only 105 pass the character test and none yield a suitable partition. At 59, [both words must likewise be asymmetric](extension/replay59.md). From 7,420,209 retained rows, 127 phase patterns reached the final test. None gave a partition with the required match counts. A [single conjugate reflection](extension/conjugate.md) is impossible at either length. The peak power minima in this class are about 113.6593 and 127.4008, above the ceilings of 108 and 120. Both unrestricted lengths remain open here.
* **Optimal ternary frequency hopping at 59.** The smallest possible maximum number of agreements with a cyclic shift is [exactly 20](extension/affine59-search.md). A 59-symbol witness attains it. The finite proof excludes 19 and therefore excludes every affine-copy Legendre pair at 59.
* **Two asymmetric words at 53.** If they are [affine copies](extension/real-pair.md#decimations), their autocorrelations are real and only multipliers $\pm23$ remain possible. The [even energy norm case](extension/affine53-even.md) is excluded. For the [odd case](extension/affine53-odd.md) the largest agreement coefficient must be 2, 3 or 4 in absolute value and the sum of its thirteen squared coefficients must exceed 8. For real autocorrelations, the [complete denominator search](extension/singles53.md) forces each denominator norm above 317,292,557.
* **Any two words at 53.** For an [unrestricted pair](extension/unrestricted53.md), 26 consecutive shifts from each of the two normalized digit lists form a basis modulo three. No five shifts of one word and six of the other can satisfy a nonzero linear relation. The independent [direct affine-copy search](extension/affine53-words.md) tests the narrower affine case.
* **Two asymmetric words at 59.** For two words with real autocorrelations and no reflection centers, the [full bounded search](extension/real-pair59.md) forces both phase denominator norms above one billion.
* **Spectral norms.** At 53 an affine pair must satisfy [the integral equation $N/R=x^2+xy+40y^2$](extension/angular53.md). For either real word the [spectral norm divided by its common digit ideal norm](extension/quotient.md) is at least 86,947,452 at 53 and 715,738,290 at 59.
* **Cyclotomic heights.** In the 53rd cyclotomic field, a nontorsion element on the unit circle has [minimum Weil height $\log(2{,}965{,}351)/52$](extension/sharp53.md). The short replay verifies all 4,110 generators with standard Python. A word with real autocorrelation attains the minimum. At 59, [the two minima differ](extension/sharp59.md). The denominator norm starts at 16,036,673 in the field and at 16,049,063 for an asymmetric word of the required composition with real autocorrelation. The exhibited word meets the power ceiling but admits no mate.
* **Matrices.** The [standard Butson construction](https://arxiv.org/pdf/2611.31067v1#page=8) yields sixth-root matrices of orders 240 and 552. The [generator](matrices.py) forms both matrices from the words and checks all 180,756 distinct row pairs using exact arithmetic. Entries are exponents of $e^{2\pi i/6}$.

## Replay

From the repository root, use Python 3.8 or later with the standard library.

```sh
python3 -IB v2/research/targets/ternary-legendre/replay.py
python3 -IB v2/research/targets/ternary-legendre/replay.py --full
```

The first command checks the receipt hashes, reconstructs both pairs, calls the [separately authored checker](../../../runs/ternary-legendre-119-275/20261210-010912-c549/checkers/pairs/checker.py), corrupts each word in turn in a temporary directory, and checks the matrices. The second adds the Python searches, dimension sieves, the segmented 100-million parameter bound and the small-cofactor test. For a second implementation of the large projection calculation use the [two replay commands](family/projection.md#finite-replay). The [census tables](census/README.md), [length-50 parent replay](negative/README.md#replay) and [large symmetry searches](extension/README.md) have separate commands and data or compiler requirements. The analytical arguments require mathematical review.

## Next handoff

1. **Verify the [two-length statement](../../../bank/open/ternary-legendre-119-275.json).** A different runtime should independently derive and implement the test from the statement and the four strings. Reject malformed words and one-symbol perturbations. Report the first failing shift or certify all 392. The archived [receipt](../../../runs/ternary-legendre-119-275/20261210-010912-c549/receipts/cert-pairs.json) records the same-runtime gate. The successful local execution is separate. The archived prompt and state use the run-relative checker directory in place of the expired temporary path.
2. **Check the structural results separately.** Start with the [six allowed weight systems](family/mixed-analytic.md) and [17-column argument](family/short-columns.md). At 275 recheck the transfer of correlation symmetries and the noncyclic cases. These claims go beyond either existence certificate.
3. **For the universal question**, regenerate the length-47 fillings or the length-50 parents independently. The [audit](census/README.md) identifies which coverage gaps still matter. At 53, prioritize asymmetric words and check new literature before expanding the search.
