# At 19 points both remaining profiles force complement symmetry

**Local partial result.** Any point-transitive normalized Boolean witness
at $(n,d)=(19,6)$ satisfies $f(x)=f(\mathbf1-x)$ identically.
This is stronger than equality of layer means. It rules out neither of the
two remaining layer profiles on its own.

Use the [layer and Fourier replay](../README.md) with point incidences.
The surviving sums of Fourier coefficients by level in the expansion of
$32h=32(1-2f)$ are

$$ (13,0,57,0,-361,0,323),\qquad (-6,0,114,0,-418,0,342). $$

The group order is divisible by 19 by point transitivity, so Cauchy's theorem
gives a 19-cycle. Label its positions cyclically. Each nonempty proper
support has 19 translates with equal integral coefficients. The constant
term squared plus the absolute level sums at 2, 4 and 6 use at least 910
out of the Parseval total 1024 for either profile. Thus the odd levels have
at most $(1024-910)/19=6$ units of squared coefficients **per list of orbit
representatives**. Level one vanishes by transitivity and its zero sum.

Let $O(x)=(h(x)-h(\mathbf1-x))/2$. This is integer valued and its scaled
expansion $32O=\sum b_S\chi_S$ consists precisely of the odd frequencies.
For a $j$-set $J$, take the mixed difference over $J$, setting each of
its bits to one minus the evaluation at zero in that bit. The result is
integer valued, so

$$\sum_{S\supseteq J} b_S\chi_{S\setminus J}
= (-1)^j2^{5-j}\Delta_J O.$$

If any supported frequency contains $J$, this polynomial is nonzero by
independence of Walsh characters. Thus the sum of the absolute coefficients
over those supports is at least $2^{5-j}$. At $j=4$ that sum must also be
even by evaluating at zero and reducing modulo two.

If level five vanishes, any nonzero cubic coefficient has magnitude at
least four, contradicting the budget. Otherwise the level-five coefficients
sum to zero, so they are either two, four or six units of magnitude one,
or a signed permutation of $(2,-1,-1)$. Indeed two coefficients of
magnitude two already cost eight. Write $h_5$ for the number of occupied
five-set orbits, $M$ for their absolute mass, and $L$ for an upper bound
on the absolute mass of the cubic orbit representatives. The only triples
$(h_5,M,L)$ needed are $(2,2,4),(4,4,2),(6,6,0),(3,4,0)$.

For $j=2,3,4$ count how many distinct cyclic $j$-set orbits occur among
subsets of these five-sets. The counts cannot exceed

$$\left\lfloor(10M+3L)/8\right\rfloor,\quad
\left\lfloor(10M+L)/4\right\rfloor,\quad
\left\lfloor5M/2\right\rfloor,$$

respectively. Indeed each incidence count per representative equals the
multiplicity seen at one fixed $J$ by double counting, since both orbit
sizes are 19. Every unit at level five contributes ten pair, ten triple
and five four-set incidences. A cubic unit contributes three pair and one
triple incidence.

Run `python3 -I -B odd.py` here. The [checker](odd.py) forms all 612
cyclic five-set orbits and enumerates increasing lists of representatives.
A partial list exceeding one of the three bounds can never be repaired.
For each completed list, try every possible placement of the double if
needed. Require even four-set counts. For every pair or triple already
covered, sum the deficits below eight or four respectively. These sums
cannot exceed $3L$ and $L$, since that is all the cubic mass can supply.
No list passes. Hence $O=0$.

The next possible attack can restrict to even Fourier levels and impose the
same mixed-difference conditions on the sign. The method here places no
symmetry condition on an unrestricted C37 witness.
