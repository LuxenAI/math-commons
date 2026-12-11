# Doubled-lag winding and equality in the color-run bound

At **period 53**, any color chosen in one word and any color chosen in its mate must have **at least 13 cyclic runs combined** in every nonzero stride. In particular, opposite any four-run color, every color has at least nine runs. The complete equality search allows arbitrary ternary rows and treats their translations independently. At **period 59**, two classes of size 20 require **at least 15 combined runs** by the smaller splits below and the [completed $6+8$ and $7+7$ searches](run-equality59.md). A small combined run count at any period also bounds the individual imaginary autocorrelations at twice the stride. [Original run bound](run-bound.md)

## A signed form of the window count

Let the length be $n=3h-1$. In a ternary Legendre pair, choose one color from each row. Write $a$ for the total size of the chosen classes and $R$ for the combined number of exits from those classes in a stride $t$, where $t$ and $2t$ are nonzero modulo $n$. Let $N_i(k)$ count the steps of one word whose digit increments by $i$ modulo three at lag $k$. Its integer winding is $w(k)=(N_1(k)-N_2(k))/3$. The mate has the opposite winding. Then
$$
                   3R\ \ge\ a+2+|w(2t)|.
$$
The following identity gives the individual defect terms even on strides with several cycles.

In each row rotate the three digits cyclically so the chosen color is 0 and call digit 1 the secondary color. Write $s$ and $r$ for the size and exits of the chosen color. Let $e_1,e_2$ be the row's agreement counts at $t,2t$. On each nonconstant cycle of the chosen-color indicator define the following counts.

* $U$ counts singleton runs of the chosen color, and $V$ counts singleton gaps between runs.
* $J$ counts singleton chosen-color runs whose neighbors have the same digit.
* $E$ counts equal first or last adjacent pairs in gaps of length at least two. Count both ends separately, including when they coincide in a gap of length two.
* $M$ counts monochromatic triples in the complement of the chosen color. Include these on cycles lying entirely in the complement, with wraparound.

For the individual slack $D=6r+2e_1+e_2-n-2s$ one has
$$
        D=U+2V+J+E+2M,\qquad
        |w(2t)|\le E+U-J=D-2(V+J+M).
$$
For the first identity, classify the local slack in the [three-position count](run-bound.md#counting-triples). A singleton gap supplies two units, while a singleton chosen run supplies one plus its endpoint agreement. A triple with exactly one chosen endpoint supplies its unchosen-edge agreement. A triple entirely in the complement supplies two precisely when monochromatic. A cycle entirely in the chosen color contributes zero.

For the winding calculation let $B_j$ be the indicator of digit 1. The signed flow from 0 to 1 at lag $2t$ equals $w(2t)$. Indeed, the matrix of transitions between the three colors has the same row and column totals, so the three net flows around the directed color triangle coincide and add to $N_1-N_2$.

Temporarily regard all chosen runs as having at least two positions. In a gap with secondary-color indicators $B_1,\ldots,B_L$, its outgoing contribution from the preceding run and incoming contribution to the following run have net value $(B_1+B_2)-(B_{L-1}+B_L)$ for $L\ge2$. A singleton gap contributes zero in this calculation. Subtract one from both two-site sums. Each resulting nonzero term has magnitude one and comes from an equal endpoint pair, counted in $E$. For a chosen singleton restore the true flow by adding the last bit of the preceding gap and subtracting the first bit of the following gap. This is zero when the flanking colors agree and has magnitude one otherwise. Entirely chosen or entirely unchosen cycles have zero flow. Thus the signed contributions are $E+U-J$ terms of magnitude one. In particular $D\equiv w(2t)\pmod2$. Summing the two inequalities uses opposite windings and the pair identity $D_X+D_Y=6R-2a-4$.

More precisely, let $P,Q$ count the positive and negative signed endpoint and singleton contributions in one row. Then $P+Q=E+U-J$ and $P-Q=w(2t)$. Substitution gives an exact pair identity:
$$
 3R=a+2+|w(2t)|+
   \sum_{\text{two rows}}\bigl(V+J+M+\min(P,Q)\bigr).
$$
At the upper winding limit in the following table, provided $3R=a+2+|w(2t)|$, there is no singleton gap, no chosen singleton with equal flanks, and no unchosen monochrome triple. All nonzero defect contributions in each row then have the same sign. Falling one unit below the upper winding limit allows exactly one combined occurrence among the four terms in parentheses.

These are necessary local limits before the finite searches below.

| Period and combined exits | Two deficient colors | Exactly one deficient | Two majority colors |
|---|---:|---:|---:|
| 53, $R=12$ | $w(2t)=0$ | impossible | impossible |
| 53, $R=13$ | $|w(2t)|\le3$ | $|w(2t)|\le2$ | $|w(2t)|\le1$ |
| 59, $R=14$ | $|w(2t)|\le2$ | $|w(2t)|\le1$ | $w(2t)=0$ |

For zero total slack, every selected run and every gap has length at least two. Each gap starts and ends with two different digits and contains no monochromatic triple. At 53 an eight-run deficient set then consists of seven dimers and one trimer. At 59 a ten-run set of size 20 consists entirely of dimers. These are statements about cyclic runs read in the common stride.

## Finite test for two prescribed run counts

Relabel the generating stride to 1. Enumerate occupied lengths summing to $s$ and gap lengths summing to $p-s$, with every length at least two. Choose the least cyclic rotation of the list of successive occupied/gap lengths. At the prime periods here there is no smaller period for these nonconstant indicators. Every translation class is represented by exactly $r$ distinct run-start lists before choosing the least rotation. Their number after choosing it is $\binom{s-r-1}{r-1}\binom{p-s-r-1}{r-1}/r$. Keep the [single- and two-color Fourier bounds](winding-construction.md#a-four-term-convolution-bound-for-arbitrary-length). The lower bound for a squared Fourier magnitude comes from its integer cyclic intersection counts and the outward 4,096-scale cosine grid. A candidate close to the ceiling can pass this filter in error, which only adds an exact system to check.

Fix the chosen indicators $A,C$ in the two rows, and let $B,F$ indicate their digit 1. The condition that the two windings cancel for every $1\le k\le(p-1)/2$ is linear:
$$
 \sum_j B_j(A_{j-k}-A_{j+k})+ F_j(C_{j-k}-C_{j+k})=0.
$$
This is the net anchor-to-secondary flow derived above. Each gap of length two has either orientation of its one opposite pair. A length-three gap has digits $u,1-u,u$ in indicator notation. In a longer gap the first and last opposite pairs each have one independent bit and the interior sites have one bit apiece. Each site's bit is thus an affine function of one binary variable. Add the two exact cardinality equations for $B,F$. If $s=h-1$ these sizes are both $h$. If $s=h$, simultaneous conjugation lets the first secondary class have size $h-1$, with either $h-1$ or $h$ for the second. Conjugating both rows preserves the real target.

Reduce the linear equations modulo 32,749. For each binary assignment of the free coordinates the pivot entries are determined. A meet-in-the-middle split matches the two halves on two pivot coordinates at all four possible binary target pairs. Check the remaining pivots, then evaluate the mass and winding equations directly over the integers. Finally discard monochromatic gap triples and test the exact agreement count $2h-2$ at every shift. Winding cancellation implies the other two directed counts must each equal $2h$ when the agreement count is correct. The code stops on an unsupported matrix shape.

| Period | Chosen sizes | Run split | Individual geometries passing the outward bound | Joint geometries | Mass systems | Binary winding solutions | Exact pairs |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 2, 2 | 1 + 1 | 1 and 1 | 1 | 2 | 2 | 2 |
| 17 | 5, 5 | 2 + 2 | 6 and 6 | 0 | 0 | 0 | 0 |
| 53 | 17, 17 | 4 + 8 | 1,964 and 87,566 | 8,216 | 8,216 | 8 | 0 |
| 59 | 20, 20 | 4 + 10 | 88 and 13,146 | 108 | 216 | 0 | 0 |

The eight period-53 assignments all satisfy the local gap restrictions. Each has a combined agreement count of 38 at stride one and 26 at stride two. Both counts should be 34. A repeat modulo 32,003 recovered the same counts. The pre-Fourier numbers of individual geometries were 247,225 and 888,030 at 53, and 680,680 and 690,690 at 59. The earlier individual bound of four runs limits the other possible zero-slack splits at 53 to $5+7$ and $6+6$, and at 59 to $5+9,6+8,7+7$. At 17 a three-run set of size five cannot be singleton-free, so ruling out $2+2$ rules out zero slack for two deficient colors altogether. [Individual lower bounds](winding-construction.md#complete-single-color-check-up-to-four-runs)

## Indexed extension and replay

The indexed implementation folds each anchor under reflection as well as translation. Independently replacing a word $X_j$ by $\overline{X_{-j}}$ keeps its entire complex autocorrelation, since reflection and conjugation each conjugate the autocorrelation at each lag. It reflects the chosen digit-zero set. Both operations are performed before the simultaneous conjugation used to choose the secondary sizes. Thus each row's reflected anchor may be folded independently. Equal run counts also permit row exchange. For faster queries, index the second-anchor magnitudes at every frequency in 32 cumulative bins. Each query admits the entire bin containing the threshold and then checks the original exact integer ceiling. The residue argument selects disjoint first-anchor indices. A full run uses residue zero and modulus one. The period-53 indexed enumeration gave the following totals. In the equal-run case only the upper triangle is needed, including its diagonal. The program prints up to eight surviving local assignments per run and every exact pair.

| Split | First folded masks | Second folded masks | Joint systems | Maximum free bits | Binary winding solutions | Valid gap fillings | Exact pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| $4+8$ | 982 | 43,785 | 2,054 | 25 | 2 | 2 | 0 |
| $5+7$ | 61,986 | 369,831 | 148,823 | 26 | 26 | 16 | 0 |
| $6+6$ | 382,837 | 382,837 | 241,221 | 27 | 52 | 44 | 0 |

At 53 the original bound already requires $R$ at least 13 when either color has 18 sites. The finite checks eliminate all three remaining run splits for the two deficient colors, proving the unconditional bound 13. Existence at this period and attainment at 13 remain open.

At period 59 the full $5+9$ index covered 36,573 folded first masks and 595,373 folded second masks. Exactly 90,447 geometries passed the joint bound. The two possible secondary-mass assignments per geometry yielded 180,894 systems, with up to 27 free bits. None has a binary winding solution. Together with the $4+10$ exclusion, this reduces the zero-slack case of two size-20 colors to $6+8$ and $7+7$. The [remaining 12,597,628 systems](run-equality59.md) exclude both, giving a lower bound of 15. The other choices of color sizes at 59 can have positive slack at 14 runs.

From this directory:

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -Wall -Wextra -pedantic run-equality.cpp -o "$D/eq"
"$D/eq" 5 2 1 1 > "$D/receipt"
"$D/eq" 17 5 2 2 >> "$D/receipt"
"$D/eq" 53 17 4 8 >> "$D/receipt"
"$D/eq" 59 20 4 10 >> "$D/receipt"
python3 -IB run-equality.py --receipt "$D/receipt"
c++ -O3 -std=c++17 -DRUN_EQUALITY_SECOND_FIELD run-equality.cpp -o "$D/alt"
"$D/alt" 53 17 4 8
c++ -O3 -std=c++17 -Wall -Wextra -pedantic run-equality-index.cpp -o "$D/index"
"$D/index" 5 2 1 1 0 1 solve
"$D/index" 53 17 5 7 0 1 solve
"$D/index" 53 17 6 6 0 1 solve
"$D/index" 59 20 5 9 0 1 solve
~~~

The [compact run output](run-equality-receipt.txt) includes the translation checks, both larger period-53 folded searches, and the complete period-59 five-plus-nine run. Replay `python3 -IB run-equality.py --receipt run-equality-receipt.txt` to check the displayed words directly. The Python check independently evaluates the signed slack on every ternary word of lengths 3 through 7 at every eligible stride, then optionally tests the physical words in the supplied search output. Rotating the digit labels covers every choice of anchor color. The period-5 positive controls include the pair $(00212,00121)$.

The optional census check `python3 -IB run-equality.py --census /path/to/cyclic-ternary-census-orbits.tsv` verified the signed inequality on all 155 supplied pairs and 43,596 stride/color choices, including 18 zero-slack cases. The table comes from the [deposit audit](../census/README.md).
