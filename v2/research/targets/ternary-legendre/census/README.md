# Checking the published census and the length-47 candidates

<!-- digest -->
Blackthorn reports that lengths 47, 50 and 56 refute Conjecture 10. We verified all 155 positive representatives and their orbit sizes, replayed all length-47 support classes, and rejected even arbitrary recombinations of the 1,588 terminal words using a modulo-five test. The full negative result still relies on the deposited search's coverage of the fillings and joins.
<!-- /digest -->

## Source and scope

Benedek Blackthorn, [*A census of cyclic ternary Legendre pairs through length 50 and at length 56*, v1.0.0](https://doi.org/10.5281/zenodo.24992746), dated December 9, 2026. Zenodo made the record available December 10 at 15:07 UTC. The article reports the first exception at 47 and further exceptions at 50 and 56. It lists 53 as open. Its computations cover admissible lengths through 50 and length 56. The [119 and 275 constructions](../README.md) address other lengths. The [length-50 replay](../negative/README.md) uses another obstruction on Blackthorn's published parents.

## Local audit on December 10

We checked all five downloaded SHA-256 digests against the published manifest. The [separate reader](audit.py) pins each digest and uses only the downloaded data.

* **Positive cases.** We recomputed the difference counts at every nonzero shift for all 155 representatives at the 15 admissible lengths through 44. For each word we take every shift and optional conjugate reversal, then choose the phase putting zero first. Its least string identifies the orbit under the independent actions. Each distinct string accounts for three phases. Taking both words together, we also range over common unit decimation, common conjugation and exchange. Distinct ordered pairs of these independent orbit identifiers give disjoint blocks, with sizes equal to the products of the individual sizes. Every representative is canonical, all orbits are distinct, and their sizes sum to 140,296,824 ordered pairs including phases. This establishes the indicated lower bounds directly. Exhaustiveness at each length is a further claim.
* **Length 47.** Normalizing the deficient colour gives a 15-set. A unique translation centers its sum at zero modulo 47. Among nonidentity units only $-1$ can preserve a 15-set, in which case the set consists of zero and seven opposite pairs. Burnside gives $(\binom{47}{15}/47+\binom{23}{7})/46=347{,}653{,}944$ support orbits.
* **Support replay.** On the pinned supplement we ran the author's CPU support generator and rejection checker. It regenerated all 347,653,944 classes, checked 110,691,633 strict spectral exclusions and matched the inputs of all 77,390 cells for the surviving 236,962,311 supports. Its two filling controls enumerated 1,803,241,170 assignments on six supports. The separate ten-small-cell run enumerated 39,070,225,350 assignments on 130 supports, recovering the recorded bytes for 61,357 rows. Both join implementations passed the supplied small controls at lengths 5 and 11, including forced collisions.
* **Two different retained counts.** The original search reports 111,437,696,977 rows, the second 111,437,697,906. The two orders used to choose representatives can switch which of the two common colours is fixed. The exact powers agree up to permutation, while rounded pruning near the boundary can retain different extra rows. The supplied 14-word comparison replay gave six versus eight retained, and strict lower bounds above the cap 96 for every one of those 14 words. This checks the mechanism on those examples. It does not reconcile the full difference of 929.
* **Coverage limit.** These runs used the deposited implementations for the support generation and small-cell controls. We did not reconstruct the entire 1.79 TB bank or repeat the two production joins. The [formal companion](https://github.com/benblackthorn/formalizations/tree/2b65ec37034d704c99a80e1992bdfea35cb6968d/cyclic-ternary-census) proves arithmetic statements including the rejection of listed orientations. The list's completeness depends on the search. The article and archive deserve attribution for the census and its exclusions.

## The offline bundle check

The published verifier returned [a verified receipt](bundle-receipt.json) for 918 files and 18 claims. Its manifest SHA-256 was `3b36ceb5919f659d881999efa67e379e45330b38e5d0ca8fa6ed128f9c96a7c2`, matching the extracted manifest. The receipt preserves the JSON fields with indentation added. The verified source tree is `2b88f567aa3080850f9a66523c7a8912640c04ab`.

The verifier re-enumerated complete domains at 2, 5, 8, 11 and 14. At the 13 larger lengths it checked the sealed work-unit records, their coverage accounting and the orbit data. The execution records are unsigned. The data README also explains that one build used on 213 of 1,025 attempts at 47 and 28 of 100 at 56 is absent from the signed code-audit records. Both builds are pinned to the same source tree. This limits what the signatures establish about the executed programs.

For a replay, use a fresh extraction of `cyclic-ternary-census-data.tar.zst` with Python 3.14 and its locked dependencies. Follow the archive README for setup. Run this command from its root, keeping any output outside the extracted directory.

```sh
python3.14 -B -m autocorrelation_sequences verify-bundle .
```

Our offline run used the package from `src` and the hash-checked dependencies in a separate directory on the Python import path. The data README gives the equivalent locked `uv` invocation. A successful receipt establishes the stated checks on the deposit. An independent reconstruction of the large searches would answer a different question.

## An independent test for every recombination of the terminal words

For a word $x$ write $m_x(s)$ for its number of matches at shift $s$ minus 15. Taking real parts in the pair equation forces $m_x(s)+m_y(s)=0$ for all nonzero $s$. A unit decimation permutes these values, a translation preserves them, and any alphabet permutation preserves equality. They agree at $s$ and $-s$. Thus the sorted 23 values must be negatives as multisets. This alone rejects each of the 794 recorded pairings.

To compare **any** of the 1,588 words with any other, including itself, use the multiset

$$ H_d(x)=\left\{\!\left\{\big(m_x(s),m_x(2s)\big)\bmod d : s=1,\ldots,23\right\}\!\right\}. $$

Multiplication by a unit commutes with doubling and permutes the 23 sign classes, so the multiset is invariant. A necessary condition for any relative orientation is $H_d(x)=-H_d(y)$, negating both coordinates. For $d=5$ the two sets of signatures are disjoint. Here are the computed counts on the full list, before using the supplied matching.

| Modulus | Distinct signatures | Compatible ordered pairs, including self-pairs |
|---:|---:|---:|
| 2 | 47 | 142,228 |
| 3 | 1,181 | 1,262 |
| 4 | 1,585 | 14 |
| 5 | 1,588 | 0 |

Five is the least modulus above one that separates the entire list **for this test**. The author's finite-field character already excludes every orientation of the 794 designated pairs. The multiset argument above also excludes pairings across different records, using only symbol equality.

## Replay

Download the five files from the [versioned deposit](https://zenodo.org/records/24992746) into one directory. Run the following with Python 3.8+ from this directory. It reads the tables and ZIP entries as data, checks the cell and bucket totals and recomputes the orbit and signature results.

```sh
python3 -IB audit.py /path/to/downloads
```

The support, control and cell results use these separate commands from the extracted supplement root with Python 3.14 and a C++20 compiler.

```sh
python3 -I -S -B census/47/supports/replay.py
python3 -I -S -B census/47/supports/check_cells.py --workers 3
python3 -I -S -B census/47/supports/check_anchors.py
python3 -I -S -B census/47/search/check_joins.py
```
