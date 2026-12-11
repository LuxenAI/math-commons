# Exact four-edit searches with an arbitrary partition of the unknown positions

This search tests a single oriented template at a time. It takes a fixed affine representative of the four changes, partitions the remaining coordinates into two disjoint sets, enforces the ternary composition and characteristic-two equations, and checks every resulting pair at every ordered lag. The [receipt](four-frontier-join.json) lists only completed templates. A partition can consist of scattered sites.

## The join equation

Use the four-site syndrome columns from the [original lag calculation](four-progressions.md). Each unknown site has three possible contributions $c_i(d)$ in a binary vector space of $p-1$ coordinates, two per representative lag. The three columns satisfy $c_i(0)+c_i(1)+c_i(2)=0$. The required syndrome after subtracting all fixed digits is $t$. For disjoint unknown sets $A,B$, let $L,R$ be the binary spans of their columns respectively. A failure of $t\in L+R$ rules out every assignment.

Otherwise choose $t=a_0+b_0$, $a_0\in L$, $b_0\in R$. Let $I=L\cap R$, whose dimension is $\dim L+\dim R-\dim(L+R)$. Any compatible pair of partial syndromes $a,b$ must satisfy $a+a_0=b+b_0\in I$. To construct a basis for $I$, eliminate the columns for $L$ modulo $R$, retaining the original vectors in the same row operations. Each dependency in the quotient gives an element of $I$; every element of $I$ comes from such a dependency. A second rank computation checks the resulting dimension. Extend this basis to the full vector space. For a completed half-assignment with $a+a_0\in I$, the first $\dim I$ coordinates of $a+a_0$ specify the entire syndrome. The same holds on the other side.

The two ternary enumerations prune a branch only if $t$ minus its partial syndrome lies outside the linear span of every still-unassigned column, including the entire opposite side. At a leaf this test proves the requisite membership in $I$. Left assignments are stored by their intersection coordinates and low bits of two digit counts. A right assignment queries the necessary composition for each permitted identity of the deficient digit. Each matching entry is checked for both exact digit counts, then for the three autocorrelation difference counts at all nonzero ordered lags. The classified edits uniquely determine the second word from the first.

The choice of partition and site order uses rank-based cost estimates. These affect runtime alone. Each receipt stores the actual left-site mask, and its complement is forced. If resources require a subdivision, pin one previously free digit and search all three children. The verifier checks the entire ternary subdivision before counting a template as complete.

## Controls and replay

~~~sh
c++ -O3 -std=c++17 -Wall -Wextra -pedantic four-frontier-join.cpp -o /tmp/tlp-four-join
python3 -IB four-frontier-join.py --controls /tmp/tlp-four-join
python3 -IB four-frontier-join.py --check
python3 -IB four-frontier-join.py --replay /tmp/tlp-four-join --p 53 --shape 0128
~~~

For 52 length-5 and length-11 templates, independent direct enumeration tries every unchanged digit and checks composition and the parities of all three digit-difference counts at every lag. It recovers 50 balanced parity joins, including three genuine pairs. Empty, full, alternating and rank-chosen left sets all reproduce the exact counts and witnesses. Fixing a single coordinate to each possible digit also reproduces its independent three-way split.

At length 53 the mixed template $0128$ with phases $0032$ has 1,789,053 parity-and-composition joins and zero exact pairs. An independently implemented disjoint-arc join reproduced the same intermediate count from a different partition. The original progression join also requires exact agreement at lags one and two in its key.
