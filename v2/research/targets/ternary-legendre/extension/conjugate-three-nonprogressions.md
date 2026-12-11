# Nonprogression supports for three conjugated edits

In the [conjugated comparison](conjugate-three-ap.md), write \(P=\overline Y\) and consider three sites where \(X\) and \(P\) differ. The progression supports have been checked. The remaining supports give the following inputs to a search.

| Period | Representatives \(\{0,1,t\}\), listed by \(t\) | With orientations | With orientations and exterior composition |
|---:|---|---:|---:|
| 53 | 3, 4, 5, 6, 7, 8, 11, 12 | 56 | 72 |
| 59 | 3, 4, 5, 6, 7, 8, 9, 19, 25 | 63 | 81 |

**Support normalization.** For every ordering \((i,j,k)\) of a three-set, the unique affine map taking \((i,j)\) to \((0,1)\) takes \(k\) to \((k-i)/(j-i)\). Use the least of the six residues. At each prime the progression has three distinct residues. Every other representative has six, as [the census](conjugate-three-nonprogressions.py) checks by enumerating all \(2\le t<p\). Its affine stabilizer is therefore trivial. Thus fixing \(0,1,t\) leaves no further permutation of the edit sites.

**Orientations.** Read the edited digits at sites \(0,1,t\) in that order. Require an actual change at each site. If the edits use only two colors, the third occupies the same sites in both rows, a case already excluded at these periods by the [common-color bound](common-color-phase.md). For edits using all three colors the two edited histograms must differ by at most one in every coordinate, since the common exterior is identical and each complete row has histogram \((h-1,h,h)\) up to permutation, where \(h=(p+1)/3\). The resulting 84 ordered edit pairs fall into seven orbits of size 12 under simultaneous alphabet permutations and exchange of \(X,P\). The representatives are

~~~
001→120   001→210   010→102   010→201   011→102   011→120   012→120
~~~

For each possible deficient color of \(X\), subtract the three edits from its total histogram and retain the exterior count triple if adding the edits of \(P\) gives another permitted histogram. The first six orientations each give one triple. The last gives three. These counts enumerate input classes. Existence of a filling satisfying the pair equations remains open.

## A local test at one lag

For a positive half-lag \(s\), orient the cycle edges \((i,i+s)\) and let \(A\) consist of edges touching the edit set. The tests need the common digits at at most six neighboring exterior sites. Write \(w(0)=0,w(1)=1,w(2)=-1\). On each edge take the increment modulo three. Edges outside \(A\) have identical increments in \(X\) and \(P\); the exact equal-winding test is therefore

\[
\sum_{e\in A} [w(\Delta_e X)-w(\Delta_e P)]=0.
\]

Let \(L\) be the total number of agreements in the two rows on \(A\), and \(U\) the number of agreements in the common exterior on the other edges. The combined agreement count is \(L+2U\). Equal winding already forces \(L\) even because \(w(d)\equiv [d\ne0]\pmod2\). Reducing the target \(2h-2\) modulo four now requires

\[
 U\equiv h-1-L/2\pmod2.
\]

The table omits neighbor assignments that fail exact winding and attaches the required exterior agreement parity to every retained assignment. For instance, at 53 with \(t=3\), \(001\to120\) and lag 1, the neighbors are 2, 4 and 52. Of 27 assignments, nine pass winding, eight require odd exterior agreement and one requires even. A full search must link these tables across lags, respect the exterior composition and check integer agreement at every lag.

## Reproduction

Run from this directory with Python 3.

~~~sh
python3 -IB conjugate-three-nonprogressions.py --control
python3 -IB conjugate-three-nonprogressions.py --table 53 3 001120 1
~~~

At period 11 the control exhausts all seven orientations on \(\{0,1,3\}\), all \(3^8\) exterior fillings and all five positive half-lags. It checks the composition test against both full histograms and compares each table entry with directed differences counted on the full words. Of 229,635 lag checks, 78,678 pass winding and 39,306 also pass the agreement congruence. The counts include unbalanced controls and refer to individual lags.
