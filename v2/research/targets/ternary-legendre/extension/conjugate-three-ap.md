# Three conjugated edits on an arithmetic progression

**Current coverage.** At periods 53 and 59 the search excludes a ternary Legendre pair differing in exactly three equally spaced sites in the conjugated comparison of [the two-edit reduction](conjugate-two-transfer.md). The three mixed orientations and all 32 directed-triangle shards are complete at each period. For the open nonprogression cases, the [support and orientation census](conjugate-three-nonprogressions.md) gives 72 composition-specific inputs at 53 and 81 at 59. The computations still need separate review.

## Statement and normalization

Use digits modulo three. Write \(X,P=\overline Y\), with \(X,Y\) the candidate pair, \(p=3h-1=2m+1\). Each row has counts \(h-1,h,h\) in some order. For lag \(s\), let \(N_i\) count increments \(i\), \(M=N_0\) and \(W=N_1-N_2\). At each nonzero lag the target is \(N_1(X,s)+N_2(P,s)=2h\). Taking both signs of the lag gives the equivalent tests
\[
 W_X=W_P,\qquad M_X+M_P=2h-2 .
\]
Translate and dilate both rows so the three edits are at \(-1,0,1\). If only two digits occur among the edits, the remaining digit is common to both rows and the [common-color bound](common-color-phase.md) would require at least five edits. Otherwise, enumerate the six edited digits with distinct entries at each edit and histogram changes in \([-1,1]\). Simultaneous digit permutations, exchanging rows and reflecting the progression give exactly four orbits of sizes 24,24,24,12. Their representatives in order are 001→120, 001→210, 010→102, 012→120.

## Mixed orientations 0, 1, 2

A radius \(j\) records the digits at \((-j,j)\). Edges avoiding the edited sites cancel in the winding difference. Thus at lag \(s\le m\) the only exterior radii involved are \(s-1,s,s+1\), restricted to \(2,\ldots,m\), including at the wrap. The [join search](conjugate-three-join.cpp) tabulates the actual edges. Both deficient digits are forced by the two edit histograms.

Take \(t=13,15\) at \(p=53,59\) respectively. Enumerate all four-radius words on \(t-1,\ldots,t+2\) satisfying the two winding equations at \(t,t+1\). Their lexicographic ranks modulo 16 assign shards. Extend to the left and right separately, imposing each remaining winding equation when its last radius becomes known. Include the edited sites in the left part. Each full winding solution has one such split.

At lags 1 through 4 no edge connects the left-only and right-only parts, since their radii differ by at least five and distance to zero is 1-Lipschitz. Thus each agreement count is the sum over the two parts minus the overlap count. This also holds for the two digit counts required to fix composition. The right and overlap use common digits, so their two-row agreements are even. Join on the two counts and four half-agreements using six bits per field, comparing full keys after hashing. Check the remaining lags exactly.

| Period | Orbit | Balanced with equal winding | After four agreements | Exact |
|---:|---:|---:|---:|---:|
|53|0|10,464,808,657|981,661|0|
|53|1|2,483,266,012|304,250|0|
|53|2|153,251,352,441|19,010,560|0|
|59|0|258,439,883,705|19,464,682|0|
|59|1|57,363,833,096|5,470,226|0|
|59|2|5,335,653,386,860|522,085,153|0|

The [join rows](conjugate-three-joins.txt) give period, orbit, cut, shard, parts, allowed and assigned four-radius words, left and right counts, full winding words and the last three columns above.

## Directed triangle 012→120

At radius \(j<m\) the contribution to \((W_P-W_X)/3\) at lags \(j-1,j,j+1\) is as follows. This comes from the six edges joining the two exterior sites to the three edits. Edges between the edits have unchanged increments.

| Physical pair | Contribution | Opposite choice |
|---|---|---|
|00, 12, 21|0| |
|02|(0,−1,+1)|10|
|01|(+1,−1,0)|20|
|11|(+1,0,−1)|22|

At \(j=m\) fold lag \(m+1\) to \(m\) with negated sign. The second row would give magnitude two at \(m\), too large to cancel. The last row would have nonzero sum over all lags, while every other radius has sum zero. Both are impossible there.

View each nonzero row as a signed edge between the indicated lag vertices. Across the cut after vertex \(j\) only radii \(j,j+1\) can cross. For balance both must cross with opposite signs or neither crosses. Mark a link in the first case. There is no link after vertex 1 or after \(m\). Thus the two adjacent link bits 00, 01, 10, 11 at a radius determine the corresponding row of the table. Every binary choice of the \(m-2\) internal links works. In a consecutive run connecting radii \(a\) to \(b\), choose 02 at \(a\), then 11,22 alternating in the interior and finally 01 for odd \(b-a\) or 20 for even. This balances every cut and forces all signs once the first is chosen. Flipping all signs within this run is the only other choice.

A run on \(L\) radii has counts \((2,L-1,L-1)\). Each free radius uses 00, 12 or 21. Hence digit zero is deficient and for \(n\) runs and \(f\) free radii exactly \(z=h/2-1-n\) free radii use 00. The number of balanced words is \(\binom fz2^{f-z+n}\) if \(0\le z\le f\), otherwise zero.

### Linear test

The [triangle search](conjugate-three-triangle.cpp) solves \((M_X+M_P)/2=h-1\bmod 2\) at all positive half-lags. Equal winding ensures the numerator is even. Reflect positions and exchange digits 1 and 2, calling this operation \(\tau\). It exchanges the two edit words, fixes each free choice and reverses the sign of every run. Exchanging rows as well fixes the template. Fix the first run sign and double counts if a run exists.

Use one binary switch per remaining sign and alternatives from 12 to 21 or 00 where allowed. Every exterior change mask \(D\), the XOR of the old and new three indicator lists, satisfies \(\tau D=D\). Exterior-only agreement enters the halved count once. Mixed terms between different switches vanish modulo two because reflection reverses the edge and preserves the digit dot product. Reject simultaneous alternatives at one radius.

More explicitly let \(E\) be the exterior baseline, \(J\) the first row's edit indicators, and star reverse positions in binary cyclic polynomials. The exterior-only change is
\[
 D^*\cdot E+E^*\cdot D+D^*\cdot D
 =D^*\cdot(E+\tau E+D).
\]
For a run, switching applies \(\tau\) to the whole run, preserving the sum of edit interactions. For a free radius the two rows' interactions agree under reflection, adding \(D^*\cdot(J+\tau J)\) after halving. The code evaluates these products by shifts. At a changed site two colors toggle, so their dot product with a vector of zero color sum is the remaining color. The free change 12→00 contributes the extra self term at \(\pm2j\). The optional verification mode recomputes each column directly.

Enumerate the binary solution space, test the exact number of zeros and physical choices, then check integer agreements and any success against all directed increments. The [link rows](conjugate-three-triangles.txt) give period, shard, parts, all and compatible link patterns, balanced winding words, soluble systems, binary vectors, maximum nullity, balanced residues and exact hits. Shards fix the five low bits in order from the link after vertex 2.

| Period | Shards | Balanced winding words | Balanced residues | Exact |
|---:|---|---:|---:|---:|
|53|0–31|27,339,788,452,560|821,600|0|
|59|0–31|1,331,150,712,115,730|4,980,116|0|

## Cross-check and replay

The [supplementary search](conjugate-three-ap.cpp) groups radii by unordered exterior digit pair after an optional swap of the right digits 1 and 2 in triangle frame 1. All equal pairs form one group. A walk on the last two physical pairs keeps a group sequence if some filling satisfies winding. Within each group sequence the directed target modulo two is affine in switches by the same reflection cancellation, since exterior edges contribute the unequal-digit indicator once. This weaker filter can retain fillings with unequal winding, so the last check uses all directed counts. The [saved rows](conjugate-three-groups.txt) give period, orbit, frame, minimum and maximum number of unequal radii, group sequences, soluble systems, binary vectors, balanced choices and exact hits. They include every frame-zero class through five unequal radii and supplementary runs. They overlap the main searches.

The [checker](conjugate-three-ap.py) independently computes split counts by histogram transfer, group counts by state propagation and triangle counts by runs. It enumerates physical fillings at 5 and 11 and tests four splits at 17. Checking the stored counts alone does not regenerate the final integer exclusions.

~~~sh
D=$(mktemp -d)
for f in ap join triangle; do
  c++ -O3 -std=c++17 -Wall -Wextra "conjugate-three-$f.cpp" -o "$D/$f" || exit 1
done
python3 -IB conjugate-three-ap.py --controls "$D/ap" "$D/join" "$D/triangle" \
  --groups conjugate-three-groups.txt --joins conjugate-three-joins.txt \
  --triangles conjugate-three-triangles.txt
~~~

Check that both periods have all 32 triangle shards and that their counts agree with the independent link calculation.

~~~sh
python3 -IB conjugate-three-ap.py --triangles conjugate-three-triangles.txt \
  --require-complete
~~~

For full native replay use each command separately. The supplementary group replay is optional.

~~~sh
python3 -IB conjugate-three-ap.py --joins conjugate-three-joins.txt --regenerate "$D/join"
python3 -IB conjugate-three-ap.py --triangles conjugate-three-triangles.txt --regenerate "$D/triangle"
python3 -IB conjugate-three-ap.py --groups conjugate-three-groups.txt --regenerate "$D/ap"
~~~
