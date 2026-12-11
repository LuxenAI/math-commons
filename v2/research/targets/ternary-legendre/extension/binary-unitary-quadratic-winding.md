# Quadratic winding equations before assigning the majority colors

A fixed pair of deficient masks gives at most 26 quadratic winding
conditions on the binary majority-color kernel at period 53. Together
with the first two bits of the required weight, the equations can reject
whole groups of orientations by linear algebra. For the fourth-power
quotient and the asymmetric input mask 4013857496834052, these conditions
exclude every orientation. Both deficient masks have weight 17 and pass
the [centered moment test](ternary-lift.md#centered-moments-of-the-deficient-masks).

## Agreement and winding give the same fourth-modulus test

Let $U$ be a binary unitary convolution operator. Start with a deficient
color mask $A$ and $B=UA$ of the required weight. The second colors
$F,G$ satisfy $G=UF$, $A\cap F=B\cap G=\varnothing$. The third colors
are the respective complements. The odd support size of $U$ makes these
the physical color masks at every site. Write $C_j$ for the translate of
a mask $C$ by $j$, and take inner products as integer overlap counts.
Define
$$
P_j=\langle F,A_j\rangle+\langle G,B_j\rangle .
$$
Binary orthogonality makes $P_j$ even, since $U$ commutes with translation.
It likewise makes each combined directed difference count $N_0,N_+,N_-$
even. Each such count sums three corresponding input/output overlaps.
Higher intersections do not generally have this property: the three
distinct singleton inputs at $0,1,5$ have empty intersection, while their
images under the fourth-power quotient intersect in the single site 47.

In each word, the outgoing and incoming counts for a given color agree
at every lag. Consequently the net cyclic flows between the three color
pairs agree, and $N_+-N_-=3(P_j-P_{-j})$ up to the choice of sign.
Exact winding requires $P_j=P_{-j}$. Moreover, since $N_-$ is even,
$$
N_0=2p\bmod4
\quad\Longleftrightarrow\quad
N_+-N_-=0\bmod4
\quad\Longleftrightarrow\quad
q_j=(P_j-P_{-j})/2=0\bmod2 .
$$
At $p=3h-1$, $2p=2h-2\bmod4$ as required. These equations give all
the [agreement tests modulo four](binary-unitary-mask-weights.md)
on this kernel using only the fixed deficient masks and one varying
majority mask. The other nonzero difference counts and the original
integer target still impose further constraints.

## Eliminating suffix assignments

Swap the two majority labels to fix $F$ to zero at the first site outside
$A$. This accounts for both labelings since $U$ maps the full mask to
itself. Write $(F,G)$ as a linear combination of binary kernel basis pairs
with coefficients $z_1,\ldots,z_d$. Each coordinate of $F,G$ is a linear
form over $\mathbb F_2$. As an integer modulo four, the XOR of a set
of bits is their sum minus twice the sum of all distinct pair products.
In the integer linear functional $P_j-P_{-j}$ the linear coefficient
of each $z_i$ is even by evaluating at the $i$th basis vector.
Dividing by two proves $q_j$ has degree at most two over $\mathbb F_2$.
The two bits for $|F|\bmod4$ are the parity of its coordinates and the
parity of the products over all distinct pairs of coordinates, also of
degree at most two. Set these bits to those of $h$.

Collect the tests in one vector-valued quadratic. The zero value and the
values on single basis vectors and their pairwise sums determine every
coefficient. Choose a suffix of $k$ bits. The vectors multiplying the
$\binom{k}{2}$ strict suffix products span a fixed space $L$, independent
of the prefix. For each of $2^{d-k}$ prefixes, project the remaining
equation to the quotient by $L$. The suffix problem there is linear in
the $k$ actual bits. An inconsistent system rejects the entire prefix.
For a consistent system, substitute only its affine solutions back into
the original quadratic. This last step checks the actual products and
removes any spurious assignments introduced by projection.

## Reproducible cases

At 53 take $U$ equal to the [fourth-power indicator](binary-unitary-53-quartic.md),
$A=4013857496834052$ and $B=95344251847200$. Their centered square
sums are 5 and 10 modulo 53. The required negative sum is $38=12^2\bmod53$.
Both masks have trivial affine stabilizers. With the majority exchange
fixed there are $2^{19}=524,288$ physical orientations. For $k=6$ the
suffix-product span has dimension 15. Only 137 of the 8,192 projected
systems are consistent and they have 139 suffix solutions in total.
None satisfies the unprojected equations. The same exclusion applies
under common translations and fourth-power dilations.

At 11, use the five nonzero squares as the quotient support and the
deficient mask $\{0,1,5\}$. There are four quadratic roots up to the
majority exchange. Three balance both rows. The [ternary norm and skew
tests](ternary-lift.md) require $N_0=2h-2\bmod3$ and
$N_+-N_-=0\bmod9$ at each lag. These retain one word pair, which also
passes every exact integer count. Its digit strings are
$00211012122$ and $20022121011$.

The [replay](binary-unitary-quadratic-winding.py) can independently
enumerate the physical color assignments by joining two input powersets
on their output intersections with $B$. It compares the projected roots
with the literal integer agreement tests on every such assignment at
both periods.

~~~sh
python3 -IB binary-unitary-quadratic-winding.py --direct
~~~
