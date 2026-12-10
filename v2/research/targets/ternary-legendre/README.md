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

The [original question](https://arxiv.org/pdf/2611.31067v1#page=13) asks about every length congruent to 2 modulo 3. [Blackthorn's census](https://github.com/benblackthorn/formalizations/tree/2b65ec37034d704c99a80e1992bdfea35cb6968d/cyclic-ternary-census) reports counterexamples at 47, 50 and 56. Its exhaustive computation awaits separate review. The [prior-art search](screen.md) found earlier examples through 44 and a classical source for the 17-factor. It located no matching pair at 119 or 275. The searches were retrospective and indexing is incomplete.

## Proof map

* **119.** [Product rigidity](beyond/rigidity.md) forces dimensions 7 and 17 for coprime arrays factoring outside one constant column. There are 784 normalized ordered products, all equivalent. See the [analytical classification](family/product119.md) or [exact enumeration](beyond/classify.py). With arbitrary exceptional columns, the [extended result](family/sieve.md) holds for $q>p+2$ and $q\ge2p-14$. The separate [endpoint argument](family/endpoint.md) treats $q=2p-3$.
* **275.** [Affine symmetries](family/symmetry.md) give at most 20 multiplier residues per component. If each has more than ten, exactly 40 normalized centered ordered pairs survive, even with independent symmetries. The proof uses [one-sided compression](family/noncyclic.md) and an [exhaustive comparison](family/search.py) of eight groups, totaling 5,857,280 word assignments.
* **35, 38 and 41.** [35](length35/README.md) and [41](beyond/README.md) reproduce known lengths. At [38](length38/README.md) we check a published pair and exclude every affine reindexing of a single word with arbitrary symbol permutation. A modular argument gives the latter obstruction also at $2p$ for primes $p\equiv31\pmod{36}$.
* **Matrices.** The [standard Butson construction](https://arxiv.org/pdf/2611.31067v1#page=8) yields sixth-root matrices of orders 240 and 552. The [generator](matrices.py) forms both matrices from the words and checks all 180,756 distinct row pairs using exact arithmetic. Entries are exponents of $e^{2\pi i/6}$.

## Replay

From the repository root, use Python 3.8 or later with the standard library.

```sh
python3 -IB v2/research/targets/ternary-legendre/replay.py
python3 -IB v2/research/targets/ternary-legendre/replay.py --full
```

The first command checks the receipt hashes, reconstructs both pairs, calls the [separately authored checker](../../../runs/ternary-legendre-119-275/20261210-010912-c549/checkers/pairs/checker.py), corrupts each word in turn in a temporary directory, and checks the matrices. The second adds the finite searches and the dimension sieve. The analytical arguments require mathematical review.

## Next handoff

1. **Verify the [two-length statement](../../../bank/open/ternary-legendre-119-275.json).** A different runtime should independently derive and implement the test from the statement and the four strings. Reject malformed words and one-symbol perturbations. Report the first failing shift or certify all 392. The archived [receipt](../../../runs/ternary-legendre-119-275/20261210-010912-c549/receipts/cert-pairs.json) records the same-runtime gate. The successful local execution is separate. The archived prompt and state use the run-relative checker directory in place of the expired temporary path.
2. **Review the classification separately.** Recheck the transfer of correlation symmetries at 275 and the reduction modulo five at 19 by 26. The two existence certificates cover neither proof. For a further product search, start with the two surviving scalar profiles at $(p,q)=(19,23)$ in [the sieve](family/sieve.py). Try mixed shifts before enumerating words.
3. **For the universal question**, obtain and replay the reported length-47 census. The [search record](screen.md) lists the gaps that matter before claiming a disproof.
