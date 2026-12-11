# Recovering a primitive-zero row from one color at 59

Call a balanced period-59 ternary row *singular* if its cube-root polynomial modulo two vanishes at either primitive factor. **The positions of any one of its three colors determine the entire unlabelled partition.** This applies to a majority color as well as the deficient color and requires no information about a mate.

In a ternary Legendre pair, one singular row forces the other row to vanish at the same primitive factor. This is the [case where all 177 relative shifts and phases give a primitive zero](primitive-zero-alignments59.md). In this case the six color sets in the two rows must lie in **six distinct affine orbits, each with trivial stabilizer**. This gives a way to reject candidates using a single color class.

## A binary reconstruction

Let \(Q,N\) be the binary indicators of the nonzero squares and nonsquares in \(\mathbb Z/59\). Let \(J\) be the all-ones mask, and write products for binary cyclic convolution. Since 2 is a nonsquare, \(Q^2=N\). At a primitive root \(z\), \(Q(z)+N(z)=1\), so their values are the two nontrivial cube roots in the binary field. The primitive cyclotomic polynomial is irreducible over \(\mathbb F_2\) since 2 has order 58 modulo 59. Consequently a binary mask specified at \(z\) has just two lifts to the full cyclic ring, differing by \(J\). Its value at 1, the parity of its size, selects the lift.

Name the given color 1 and write \(M,B,C\) for the masks of \(1,\omega,\omega^2\). At a place where the row vanishes,
\[
          M+B+C=0,\qquad M+\omega B+\omega^2 C=0 .
\]
Thus \(B(z)=\omega M(z)\) and \(C(z)=\omega^2 M(z)\). In either order the two primitive values are those of \(QM,NM\). Each of these has the same augmentation as \(M\) because \(Q,N\) each have 29 sites.

* If \(|M|=19\), the two majority masks must be \(J+QM,J+NM\). This specifies the partition up to exchanging their names.
* If \(|M|=20\), the other majority mask must be either \(QM\) or \(NM\), and the deficient mask is \(J\) plus the other product. Here \(QM+NM=M\), since \(Q+N=J+1\) and \(JM=0\). On the nonempty set \(M\), the two products are pointwise complementary. At most one can vanish on all of \(M\), as the other majority class must do. This selects at most one partition.

In either case check disjointness, union and the sizes \(19,20,20\). Any accepted partition supplies a singular row: select the assignment of the two cube roots giving the displayed primitive equalities. For a deficient input \(M\), disjointness has a direct interpretation. At each site of \(M\) the number of other sites whose difference to it is a nonzero square must be odd. Outside \(M\), exactly one of the two proposed majority masks already contains each site.

Adding a point at infinity to the deficient mask gives a partition into
three equal blocks. The [projective symmetry](singular59-projective.md)
of this partition permits any point to be removed after a change of
coordinates, yielding another singular row.

## Consequences for a pair

An affine site change preserves singularity. A shift multiplies a primitive evaluation by a unit, and a dilation permutes the two primitive factors. The reconstruction is therefore equivariant for unlabelled partitions. An affine map fixing a single color or carrying it to another color in the same row must carry the entire partition to itself. An affine map carrying a color to a color of the other singular row would carry one partition onto the other. The period-59 results rule out a nonidentity site symmetry of either component even with a color permutation, and rule out two affine-copy rows even with relabelling. These give the six disjoint orbits, each of size \(59\cdot58=3{,}422\). [Component symmetries](replay59.md) · [Affine-copy exclusions](affine59-search.md)

The two deficient masks of such a pair also have identical binary overlap parities at every lag. They determine a [binary unitary quotient of large order](primitive-zero-color-quotient59.md), even though the individual row polynomials have a zero primitive component.

## Controls

A [standalone check](primitive-zero-colors59.py) enumerates all 5,775 unlabelled partitions with sizes \(3,4,4\) at period 11 and tests both primitive evaluations by polynomial arithmetic. The 55 singular partitions agree with reconstruction from every possible 3-site or 4-site input. At 59 the three masks
\[
     570831255185130367,\qquad 1118844439888000,\qquad 4510652678405120
\]
give an explicit singular row. The first mask is deficient and reflected. Reflection exchanges the other two, so the whole row has a symmetry that excludes it from a Legendre pair. The control recovers the partition from each color after all 58 dilations and three translations. The [full census](singular59-census.md) excludes all singular pairs at 59.

~~~sh
python3 -IB primitive-zero-colors59.py
~~~
