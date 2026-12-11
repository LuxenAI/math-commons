# Projective symmetry of singular partitions at 59

Add a point $\infty$ to the deficient color of a balanced singular row at
period 59. The resulting unlabelled partition of the projective line into
three blocks of size 20 is closed under **every fractional linear change
of coordinates**. In particular any one of the 60 points can serve as
the puncture that returns the partition to a singular row. This lets us
enumerate rows by projective orbits. Integer autocorrelations still need
to be checked after returning to the finite line.

## A binary test on the projective line

Use the representatives $v_x=(x,1)^T$ for finite points and
$v_\infty=(1,0)^T$. For a block $S$ of size 20 define
\[
 f_S(x)=\sum_{y\in S,\ y\ne x}
    [\det(v_x,v_y)\text{ is a nonzero square}] \pmod 2 .
\]
For finite $x,y$ the determinant is $x-y$. A term with $y=\infty$
and $x$ finite contributes zero since $-1$ is a nonsquare. At
$x=\infty$ each finite point contributes one.

Let $Q,N$ be the binary indicators of the nonzero squares and nonsquares
and $J$ the all-ones mask on the finite line. By
[single-color reconstruction](primitive-zero-colors59.md) a singular
partition has finite masks $A,B=J+QA,C=J+NA$ in a suitable order,
with $A$ deficient. Products are cyclic convolutions over the binary
field. We have $Q^2=N$, $QN=1$ and $QJ=J$. Hence $QA=J+B$, $QB=C$ and
$QC=J+A$. Writing $D=A\cup\{\infty\}$ gives the following values.

| function | on $D$ | on $B$ | on $C$ |
| --- | --- | --- | --- |
| $f_D$ | 1 | 0 | 1 |
| $f_B$ | 0 | 0 | 1 |
| $f_C$ | 0 | 1 | 1 |

In particular each function is constant on its own block and separates
the other two. Conversely it suffices to check this property for the
block containing $\infty$. Its constant must be one because 19 finite
points contribute at infinity. On the finite line the zero set of $QA$
is then one of the other two blocks. The other is the remaining complement,
which equals $J+NA$ since $(Q+N)A=J+A$. This recovers a singular row.

## Why the three blocks move together

Represent a projective change $g$ by an invertible matrix $G$. Write
$Gv_x=s_x v_{g(x)}$ and let $b_x$ and $c$ be the nonsquare indicators
of $s_x$ and $\det G$, respectively. For distinct points $x,y$ the
square indicator changes by $c+b_x+b_y$ modulo two. Summing and writing
$T=\sum_{y\in S} b_y$ gives
\[
 f_{gS}(gx)+f_S(x)=
 \begin{cases}
 c+T & x\in S,\\
 T & x\notin S.
 \end{cases}
\]
Both constancy inside the block and separation outside it are preserved.
Apply this to the block that maps to the one containing infinity. The
converse just proved gives the claim.

## Recovering the affine classes

Every projective map taking a finite point $t$ to infinity is an affine
map after $x\mapsto1/(x-t)$, with the old infinity sent to zero. For
$t=\infty$ use the identity followed by an affine map. Thus testing 60
punctures recovers all finite affine classes in a projective orbit. For
each puncture the 19 remaining points of the punctured block determine
the full partition. To compare masks modulo affine maps, translate their
centroid to zero, then take the least bit mask among all 58 dilations.

There is a useful count check. If $r$ of these punctures return the
initial affine class and its affine stabilizer has order $s$, then its
extended partition has projective stabilizer of order $rs$. For each such
puncture exactly $s$ affine maps return the initial partition, by the
uniqueness of reconstruction. The projective orbit contributes
$60\cdot59\cdot58/(rs)$ partitions on the fixed set of points, with
color names forgotten. This must agree with the sum of the affine orbit
sizes over distinct punctured classes.

## Controls

The [control](singular59-control.py) checks the analogous calculation
at 11 by direct primitive evaluations on all 5,775 balanced partitions.
Exactly 55 are singular. The three whose deficient sets contain both
0 and 1 recover all 55 by puncturing and affine maps. For the explicit
[period-59 fixture](primitive-zero-colors59.md#controls), all 60 punctures
reconstruct the full transformed partition.

~~~sh
python3 -IB singular59-control.py
~~~
