# No three-position change at period 53

The two words of a length-53 ternary Legendre pair must differ in **at least four positions** in every alignment that preserves the pair equations. Distance zero, one and two were excluded by the [short-difference argument](two-changes.md). For distance three the [direct receipt](three-direct-53.json) covers all 86 balanced templates and all 219,484,697 joined completions. None is a pair. This proof for distance three needs neither an assumed list of difficult templates nor a cyclotomic factorization.

## Enumerate the statements to test

A change is an oriented edge of the three-letter alphabet. Translate and dilate three distinct positions to $(0,1,t)$. A common permutation of the letters fixes the first change as $0\to1$. The [template generator](three-direct.py) tries all six arrows at each other changed position. It retains an assignment precisely when the unchanged positions have nonnegative letter counts that make both rows' compositions permutations of $(h-1,h,h)$, with $h=(p+1)/3$.

To choose one representative, try each of the six orderings of the three sites and both row orders. Relabel the source and destination of the new first arrow to 0 and 1, applying the same permutation to both rows. The minimum resulting triple is canonical. This constructs 86 templates at 53 and 96 at 59. The enumeration in [the norm reduction](three-changes53.md) derives the same sets using sixth-root exponents. Translations and phase rotations of individual rows, conjugate reversal of either row, or a common dilation preserve the conclusion. An arbitrary relative dilation need not preserve the pair equations.

## Complete the unchanged positions

Let $X,Y$ be the two phase words reduced modulo two, $D=X+Y$, and use the dagger for coefficient conjugation and reversal. At every lag a pair requires $XX^\dagger+YY^\dagger=0$. Thus
$$
  XD^\dagger+DX^\dagger=DD^\dagger .
$$
For fixed changed letters this equation is linear in the common, unassigned letters over $\mathbb F_2$. Each lag equation sees only the positions at that lag from the three changes. The [exact join program](three-mixed.cpp) positions the changes in a short interval, enumerates one side of the cyclic word from each end, and rejects an incomplete assignment only on an equation all of whose terms are known. Crossing equations contribute exact partial values to the join key.

The key also enforces identical digits on the overlap, the two independent composition counts, and the first two complete integer shift conditions. Every edge for those shifts is assigned to exactly one side. Membership filters can introduce extra probes, and every prospective join still requires exact equality of the full keys. The resulting words are checked at all $p-1$ nonzero shifts. For each shift the first two directed counts determine the third since the three counts sum to $2p$.

At 53 the sorted index completed 75 templates. A separately compiled hash index completed the other 11. The latter independently reproduced the 190,245 joins from the original mixed-template sweep. The totals include 219,294,452 joins from the first 75 templates. The [receipt checker](three-direct-receipt.py) regenerates the complete template set, checks the individual run summaries and optionally reruns every one with either index. Direct enumeration at lengths five and eleven supplies genuine positive and negative controls and checks the join count before the last shift tests.

```sh
D=$(mktemp -d)
c++ -std=c++17 -O3 -DTHREE_MIXED_HASH three-mixed.cpp -o "$D/join"
python3 -IB three-mixed.py "$D/join" --controls
python3 -IB three-direct-receipt.py --p 53 --binary "$D/join"
```

## A six-line arithmetic test for the reciprocal triples

Three templates at each length also admit a much shorter independent test. Their characteristic-two difference can be centered and scaled to $1+dZ^a+\bar dZ^{-a}$, $a\ne0$. At a primitive $p$th root its vanishing would give $(dZ^a)^2+dZ^a+1=0$, forcing an element of order divisible by $p$ to have order three. The difference is therefore nonzero at every primitive root. The [reciprocal argument](two-changes.md) gives $Y=\lambda Z^tX^\dagger$ first in the four-element field and then for the actual letters. A common translation and phase rotation put this in the form $Y=X^\dagger$. The normalization preserves the product $D_c\bar D_c$ of the complex defect $D_c=(X-Y)/(1-\omega)$.

For a genuine pair, at primitive frequencies the element $U=X+Y$ is now fixed by the dagger. Thus $4(p+1)-3D_c\bar D_c=U^2$ must be a square after reduction at any split rational prime. The [small checker](three-reciprocal.py) evaluates the three normalized templates $(2,0,3),(2,2,4),(2,3,0)$. A nonsquare modulo 3181 excludes each at 53, and a nonsquare modulo 709 excludes each at 59. The two genuine reciprocal distance-three templates at length five pass the analogous positive control. This supplemental calculation is independent of the large completion counts above.
