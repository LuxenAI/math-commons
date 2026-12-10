**Decision on 10 December 2026.** The universal claim has a deposited computational disproof. Review its coverage before treating it as independently established here. The [119 and 275 target](../../../bank/open/ternary-legendre-119-275.json) is eligible for retrospective verification. Local evidence was available to the screener.

<!-- digest -->
Earlier public certificates cover every admissible length through 44. Our length-35 pair is equivalent to the first archived example.
Blackthorn reports nonexistence at 47, 50 and 56. The [archive audit](census/README.md) distinguishes checked results from remaining coverage assumptions.
No matching construction at 119 or 275 surfaced in this search. Priority and method novelty remain unconfirmed.
<!-- /digest -->

## Exact target

> Ternary Legendre pairs exist for every admissible length $\ell\equiv -1\pmod 3$.

Kotsireas, Liu and Winterhof, [*k*-ary Legendre pairs, v1, Conjecture 10, p. 13](https://arxiv.org/pdf/2611.31067v1#page=13), 23 November 2026. For $n=\ell\ge2$, put $\omega=e^{2\pi i/3}$. For each nonzero cyclic shift $s$, count all $2n$ differences $x_j-x_{j+s}\bmod3$ across the two exponent words. If $n=3h-1$, [equation (1)](https://arxiv.org/pdf/2611.31067v1#page=1) is equivalent to the counts $(2h-2,2h,2h)$ by $1+\omega+\omega^2=0$. The source supplies lengths through 32 and the family $3^r-1$. Its open-case list predates the records below.

## Sources read and prior-resolution search

| Date | Source and check | Consequence |
|---|---|---|
| Nov 25 | [Moreno-Mejía and Jiménez-Hernández](https://zenodo.org/records/24526883), ZIP README and data. I checked the first pair at each of 35, 41 and 44 at every shift. | First matching archive located for these lengths. Its tables contain 120, 60 and 103,840 rows in restricted searches, respectively. |
| Nov 25–26 | [Wu](https://zenodo.org/records/24531165), [paper and searches](https://github.com/KenWuqianghao/kenwu-lab/tree/c690e3290f746a693a30c88286844905558d5432/results/ternary-legendre-pair-35) and [Omega](https://github.com/the-omega-institute/trureturing/issues/34543). I verified both displayed 35 pairs by direct counts. | Wu already used multiplication by 6 and reports 2,400 ordered pairs. His [27 restricted runs at 38](https://github.com/KenWuqianghao/kenwu-lab/blob/c690e3290f746a693a30c88286844905558d5432/results/ternary-legendre-pair-35/NUMBERS.md) and [Omega's multiplier-7 test](https://github.com/the-omega-institute/trureturing/issues/34556#issuecomment-7199290120) found zero pairs in their scopes. |
| Nov 27 | [Hamor v1.2](https://zenodo.org/records/24601263). I checked all five [listed representatives](https://github.com/michaelhamor/ternary-legendre-pair-38/blob/v1.2/classes38_annotated.txt) at each of 37 shifts, obtaining $(24,26,26)$ throughout. | Length 38 is settled. Completeness of the five-class census is Hamor's claim. I checked existence only. |
| Nov 28 | [Cannon's priority correction](https://zenodo.org/records/24630538). I checked the four [displayed pairs](https://github.com/Mike-Cannon/ternary-legendre-pairs/blob/main/README.md) at every shift. | Confirms the earlier positive results through 44. |
| Dec 9 | [Blackthorn's companion](https://github.com/benblackthorn/formalizations/tree/2b65ec37034d704c99a80e1992bdfea35cb6968d/cyclic-ternary-census) reports a census through 50 and at 56, including unrestricted negatives at 47, 50, 56. The [manifest](https://github.com/benblackthorn/formalizations/blob/2b65ec37034d704c99a80e1992bdfea35cb6968d/cyclic-ternary-census/palomar/formalization.yaml) covers integral complements and an inert-prime obstruction. | The [project index](https://github.com/benblackthorn/formalizations/blob/2b65ec37034d704c99a80e1992bdfea35cb6968d/README.md) says reserved DOI and unregistered Palomar entry. Exhaustiveness requires the separate computation. Treat the claimed disproof as pending review. |
| Dec 10 | [Blackthorn, v1.0.0](https://doi.org/10.5281/zenodo.24992746). The released deposit supplies the article, data and supplement. We verified the five file hashes, the 155 positive orbits, support classes and terminal exclusions at [47](census/README.md) and a different lift obstruction on every supplied parent at [50](negative/README.md). | The source reports a computational disproof. A full independent search replay remains outstanding. Its first undecided length is 53. |

### Comparison at length 35

Write $a,b$ for the [local exponent words](length35/README.md). Direct comparison of all digits gives the following rows, with indices reduced modulo 35 and signs modulo 3.

- The first Moreno-Mejía and Jiménez-Hernández row is $(a_j,b_{14-j})$.
- Wu's row is $(-a_{17j+7},b_{17j+7})$.
- Omega's row is $(a_{2j},-b_{2j+7})$.

Each component has real autocorrelations, so reversal or conjugation of one component preserves its profile. I also generated the transforms under a common unit multiplier, separate translations by multiples of seven, separate conjugations and optional exchange. Their set has 2,400 elements and contains all 120 deposited length-35 rows. This comparison concerns those transformations and the deposited data. Wu's count of all pairs fixed by multiplication by 6 requires a separate exhaustive check.

## Significance and crossover checks

- **119.** The [product construction](beyond/README.md) uses a known kind of one-zero perfect factor. The [classical affine relative difference set construction](https://d-nb.info/105442005X/34#page=127) generates almost $p$-ary perfect sequences. In $\mathbb F_{256}$ take $z$ to be the residue of $X$ modulo $X^8+X^4+X^3+X^2+1$. I enumerated its 255 distinct nonzero powers. Put $t=z^{15}$ and $g=z^{17}$. For $j\ne0\bmod17$, the base-$g$ discrete logarithm of $t^j+t^{-j}$, reduced modulo three, gives exactly the displayed beta digits. This traces the 17-factor to a standard construction. The pairing with the seven-factor, special column and decimation condition require additional identities.
- **275.** The [constant-match construction](family/README.md) is also a cyclic partitioned difference family of block sizes 91, 92, 92 and index 91. Equal-symbol ordered differences give the within-block differences. Conversely a partition with those counts gives a word and its conjugate satisfying the pair equations. This is a zero-difference balanced function with three outputs and an optimal frequency-hopping sequence for cyclic Hamming autocorrelation. Indeed the mean nonzero-shift match count is $(91\cdot90+2\cdot92\cdot91)/274=91$. See [Ding, Wang and Xiong](https://www.cse.ust.hk/faculty/cding/JOURNALS/it141.pdf#page=1) and [Xu, Qu and Cao, Table 1](https://www.aimsciences.org/article/doi/10.3934/amc.2020120). The latter's three displayed constructions each include singleton blocks. No matching parameters emerged in the checked sources.
- **Other alphabets.** [Jedwab and Pender](https://arxiv.org/pdf/2408.08472) and [the newer quaternary examples](https://arxiv.org/pdf/2609.04589) use fourth roots. A Butson matrix of the corresponding order alone does not supply two cyclic third-root words. The implication in the source's Corollary 6 goes from a pair to a matrix.

## Full vs partial

One verified exhaustive negative at an admissible length refutes the conjecture. An affirmative solution must cover all admissible lengths. Finite positives remain useful even in the presence of a counterexample because they yield explicit Butson matrices and constrain any future classification. The [Left to Solve page](https://lefttosolve.com/p/arxiv-2611.31067) still listed the conjecture as open. A tracker label cannot resolve a conflict with a computational claim.

## Attacks

1. At 47, audit the step from supports to a complete bank of fillings and the production joins. At 50, independently regenerate the parent list. The [replay notes](census/README.md) record coverage so far.
2. For product constructions, test the short factors at every local shift before expanding the full word. Track which conditions come from a particular distinguished column.
3. At $n=3h-1$, try constructing cyclic partitions with sizes $(h-1,h,h)$ and index $h-1$. Check the match count first at shifts of each prime order, then at every shift. A failed partition only excludes conjugate partners in that search class.

## Search failures and limits

OpenAlex work W7239348153 reported zero indexed citations and its citing-works endpoint returned zero rows. Title and phrase searches nonetheless found four separate deposits. Scholar was inaccessible and Semantic Scholar returned HTTP 429. The native arXiv all-fields page and export API found the source. Full-text coverage came from indexed web searches and direct PDF inspection, with incomplete coverage of recent manuscripts. On December 9, Zenodo and DataCite both returned 404 for the reserved DOI. We retrieved the deposit from Zenodo on December 10. GitHub searches have ranking limits. General web indexing missed several directly accessible archives. This screen did not replay external Lean builds or full census searches. Refresh these records before any priority claim.

<details>
<summary>Exact search strings and coverage by venue</summary>

The literature search engine returned predominantly quaternary and binary records. The source and correction records above came from the native APIs and repository searches. General web queries for the remaining venues produced no stronger match in the results reviewed.


```text
OpenAlex work doi:10.48550/arxiv.2611.31067, filter=cites:W7239348153
OpenAlex search
"ternary Legendre pairs"
"cyclic ternary Legendre"
"ternary Legendre" "119"
"ternary Legendre" "275"
Scholar and arXiv all fields, newest first on arXiv
"ternary Legendre pairs"
Semantic Scholar lookup arXiv:2611.31067
Zenodo
title:"ternary Legendre"
"cyclic ternary Legendre"
"ternary Legendre" AND "119"
"ternary Legendre" AND "275"
DataCite
titles.title:"ternary Legendre"
titles.title:"cyclic ternary Legendre"
GitHub code, default branches
"ternary Legendre pairs"
"cyclic ternary Legendre"
"ternary Legendre" "38"
"2611.31067"
"ternary Legendre pair" "119" "275"
"ternary Legendre" "53"
GitHub repository search
"ternary Legendre"
GitHub issues
"ternary Legendre" OR "2611.31067"
"Legendre pairs" "38" OR "35"
GitHub code scoped to 1337isnot1337/solved-conjectures, leanprover-community/mathlib4, teorth/erdosproblems, google-deepmind/formal-conjectures, google-deepmind/cryptids, LuxenAI/math-commons
"Legendre pair"
"ternary Legendre"
GitHub code scoped to 1337isnot1337/solved-conjectures
"Legendre" path:HISTORY.md
Local atlas, target reports and bank
Legendre pair|2611.31067
Literature search engine
ternary Legendre pairs
k-ary Legendre pairs Kotsireas Liu Winterhof
Legendre pairs length 35 cube roots of unity Butson length 38
Indexed web
"ternary Legendre pairs" "35" "38" after:2026-11-22
"k-ary Legendre pairs" "Conjecture 10" Kotsireas Liu Winterhof
"ternary Legendre pair" length 35 OR 38 OR 41 OR 44 after:2026-11-22
"2611.31067" Legendre after:2026-11-24
"ideal autocorrelation" "p-ary" sequences nonexistence n+1 prime power ternary period 35
"ideal autocorrelation" ternary "length 35" perfect ternary sequences period 38 41
"ideal two-level" sequences "p-ary" period 35 38 non-existence difference balanced functions Singer conjecture
"ternary" "Legendre pairs" generalized periodic complementary phase shifts almost complementary pairs cube roots of unity autocorrelation -2
"3-phase" "periodic" almost complementary sequence pairs roots of unity autocorrelation "-2" polyphase complementary sets pairs
"ZDB" functions cyclic "(35,3,11)" zero difference balanced function ternary 35 partitioned difference families 38
"two circulant" "Butson" order 72 78 "third roots" balanced Legendre pairs
"ternary Legendre pairs" site:github.com OR site:zenodo.org OR site:hexagonmath.org OR site:palomar.ai OR site:aixiv.online
"Legendre pairs" site:mathoverflow.net OR site:math.stackexchange.com OR site:lefttosolve.com
"Legendre pairs" site:github.com/1337isnot1337 OR site:github.com/google-deepmind/formal-conjectures OR site:github.com/teorth/erdosproblems OR site:github.com/leanprover-community/mathlib4
"ternary Legendre pairs" site:arxiv.org after:2026-11-23
"2611.31067" site:openalex.org OR site:scholar.google.com OR site:semanticscholar.org OR site:zbmath.org OR site:mathscinet.ams.org
"Kotsireas" "Liu" "Winterhof" "k-ary Legendre pairs" references cited by after:2026-11-24
"Legendre pairs" "35" "38" "ternary" site:arxiv.org/abs/2612 OR site:arxiv.org/pdf/2612
"A census of cyclic ternary Legendre pairs" 38 Blackthorn
"cyclic ternary Legendre" 35 38 47 50 56 nonexistence 2026 Palomar Zenodo
"24992746" Legendre pair census data Blackthorn ternary
"ternary Legendre pairs" "119" OR "275" sequences ternary periodic Kotsireas
"Legendre pair" "119" cyclic 3-ary cube roots sequence design multiplier
"Legendre pair" "275" ternary "cyclic" periodic autocorrelation
"ternary Legendre" "53" OR "56" OR "59" OR "62" OR "65" OR "68" length
"partitioned difference family" "(119" 39 40 cyclic 3 frequency hopping ZDB
"partitioned difference family" "(275" 91 92 cyclic 3 frequency hopping ZDB
"119,3,39" "275,3,91" zero difference balanced functions cyclic difference systems of sets
"39,40,40" "91,92,92" cyclic partitioned difference family three block zero difference balanced function
"ternary" ideal autocorrelation "119" OR "275" cyclotomic families 3-phase sequences perfect -1
"ternary" "partitioned difference families" optimal difference systems of sets 3 symbols cyclic 119 275
"zero-difference balanced" "cyclic" almost balanced 3 outputs partition difference families constructions maximum distance
"ternary Legendre pairs" OR "cyclic ternary" 2026 119 275 site:zenodo.org OR site:github.com OR site:arxiv.org OR site:hexagonmath.org
"17" "16" "3" "circulant" complex generalized weighing matrices CGW(17,16;3) conference ternary nearly perfect
"17" "16" "3" nearly perfect p-ary sequences one zero order 17 ideal autocorrelation conference
"ternary" "17" "almost perfect" root of unity 16 conference matrix circulant Singer relative difference sets
"275" "91" partitioned difference family three blocks "92" cyclic group optimal frequency hopping sequences
"(275, 3, 91)" "cyclic" zero-difference balanced OR "frequency-hopping" OR "difference family" OR "ZDB"
"(275,3,91)" cyclic balanced word, partitioned difference families frequency hopping sequence 275 constant composition code
"275" "92" "91" optimum constant composition codes frequency hopping sequences partitioned differences 3 blocks 275, 275, 184
"275" "partitioned difference families" optimal ZDB functions cyclic group sets zero difference balanced 25·11
"three blocks" "partitioned difference families" "cyclic" three block PDFs Szekeres ZDB Buratti
"275" "partitioned difference family" cyclic ZDB number 3 outputs near perfect difference system of sets (275, 3, 184)
"275" "119" "Legendre pairs" roots of unity cubic phase
"almost p-ary perfect" "17" "3" conference theorem constructions
"almost p-ary" perfect sequences p divides q-1 q+1 relative difference sets trace Gauss 17
"almost p-ary" "perfect" prime power "q+1" Ma Ng relative difference set ideal autocorrelation
"partitioned difference families" "three" blocks pdf 3 blocks n = 3k-1 Buratti Mario survey 2023 block sizes cyc
"partitioned difference families" "three blocks" parameter tables "block sizes" cyclic length 3-block classified survey
"partitioned difference families" "three blocks" cyclic 3 (v+1)/3 near equal size theorem 2025 2026
"zero difference balanced" "three" cyclic near balanced functions codes 3-block nearly equal partitioned difference families index (n-2)/3
"partitioned difference families" "three" "3" cyclic 3 blocks edge K3 word ZDB balanced two values q-1
```

</details>
