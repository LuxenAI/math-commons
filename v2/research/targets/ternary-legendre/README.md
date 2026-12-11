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

* At 53 the [complete winding calculation](extension/even-windings53.md) forces both words to have at least two odd windings up to sign. This strengthens the [real-correlation exclusion](extension/real53-result.md). In every alignment preserving the equations there must be at least [five differences at 53](extension/four-frontier-coverage.md) and [four at 59](extension/three-mixed.md). The [run bound and equality check](extension/run-equality.md) force every two colors chosen from opposite words to occupy at least 13 combined intervals at 53 and 14 at 59 in each nonzero stride. The [two size-20 colors case at 59](extension/run-equality59.md) requires at least 15. The [reconstruction theorem](extension/ternary-lift.md) leaves at most two mates for a fixed word and fixed positions of the mate’s deficient color. At 59, a [difference with a primitive finite-field zero](extension/asymmetric59-lift.md) needs at least 16 changed positions. Existence at both lengths remains open.
* [The detailed proof map](proof-map.md) covers the product constructions, external census, affine exclusions and every supporting result.
* For applications, start with [frequency-hopping minima](extension/hopping.md), [cyclic partitioned difference families](extension/hopping-split.md) or [ternary self-dual codes of length 108](extension/codes108.md).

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
3. **For the universal question**, regenerate the length-47 fillings or the length-50 parents independently. The [audit](census/README.md) identifies which coverage gaps still matter. At 53, use the [current search map](frontier.md) to avoid repeating completed work. Recheck new literature before making a priority claim.
