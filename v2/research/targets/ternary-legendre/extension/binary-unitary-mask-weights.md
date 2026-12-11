# A cubic test on the color masks of a binary quotient

Strip the global phase and translation from a [binary weight-13 quotient](binary-unitary-53-quartic.md) and call its support \(S\). For a first-row color mask \(A\), its candidate output mask is the symmetric difference \(TA=\bigtriangleup_{a\in A}(S+a)\). If the output has no zero letters, these three masks are its color classes. Each preserves its weight modulo two, and hence the odd-sized deficient class (17) must stay deficient, while each other class must retain size 18. Reducing each required weight equality modulo eight gives a necessary cubic equation in the input digits. The equations also admit a lag-by-lag agreement test.

## The weight discrepancy

Write \(n_{ab}=|(S+a)\cap(S+b)|\) and \(n_{abc}=|(S+a)\cap(S+b)\cap(S+c)|\). Unitarity over the binary field makes every \(n_{ab}\) even for \(a\ne b\). At a site contained in \(m\) translates its output bit as an integer is

\[
 (1-(-1)^m)/2 = m - 2\binom m2 + 4\binom m3 \pmod 8 .
\]

Summing over sites shows \(|TA|-|A|\) is divisible by four. Its next bit is

\[
 q(A)=\frac{|TA|-|A|}{4}\bmod2
     = |A|+\sum_{\{a,b\}\subseteq A} n_{ab}/2
            +\sum_{\{a,b,c\}\subseteq A}n_{abc}\pmod2 .
\]

Here the linear coefficient is \((13-1)/4\equiv1\pmod2\). The same equation holds for a binary unit of any weight \(k\equiv1\pmod4\) with linear coefficient \((k-1)/4\). For a prescribed support, all coefficients are fixed before choosing \(A\). Each color mask of a physical balanced candidate must satisfy \(q(A)=0\).

For the fourth-power subgroup \(S=H\), the pair coefficient is 1 precisely at a quadratic-residue difference, by the [overlap counts](binary-unitary-53-quartic.md). A triple coefficient is invariant under translation and multiplication by \(H\). Every three-set has trivial stabilizer in this group of order \(53\cdot13\): a stabilizer acts faithfully on its three points and its order divides both \(6\) and \(689\). Thus there are \(\binom{53}{3}/689=34\) triple classes. To name one, send each member in turn to zero, multiply by all \(h\in H\), sort least residues and take the least resulting triple. Exactly 14 representatives \((0,b,c)\) have coefficient 1:

~~~
(1,5) (1,6) (1,11) (1,15) (1,19) (1,20) (1,22)
(1,27) (1,31) (1,32) (1,33) (1,34) (1,51) (2,14)
~~~

For example, the 17 sites \(0,2,\ldots,32\) give output weight 21, so the cubic rejects that deficient mask. The interval \(0,1,\ldots,16\) passes the cubic but has output weight 25. Exact weights, disjoint output colors and the pair equations are still required.

## Congruences on the agreements

For the three color masks \(A\) of \(X\), let \(M_X(s)=\sum_A|A\cap(A+s)|\). Define \(M_Y(s)\) analogously for physical output masks. Apply the discrepancy formula to \(A\triangle(A+s)\), using that \(T\) commutes with translation. If each color retains its weight, then

\[
 2q(A\triangle(A+s))\equiv |A\cap(A+s)|-|TA\cap(TA+s)|\pmod4 .
\]

With \(p=3h-1\) the integer target is \(M_X(s)+M_Y(s)=2h-2\). Its residue modulo four is therefore equivalent, for balanced physical outputs, to

\[
 \sum_A q(A\triangle(A+s))\equiv M_X(s)-(h-1)\pmod2 .
\]

These checks express necessary conditions on the input row alone. They can be used as Boolean constraints in a search over an incomplete row. For an already filled row direct binary cyclic convolution also gives the exact weights.

## Control and replay

The [checker](binary-unitary-mask-weights.py) builds the pair and triple coefficients from the support. At 11 the five nonzero squares form a binary unit, so it checks the discrepancy bit on all 2,048 masks against direct convolution. It enumerates all 11,550 rows with ordered composition \((3,4,4)\). The 1,210 with balanced, physical outputs supply 6,050 positive half-lag checks, of which 3,850 meet the agreement target modulo four. Every decision agrees with counting agreements directly in both rows. The target-period control compares mask weights on both interval sizes under all 52 nonzero dilations. This is a filter for a prescribed quotient, with no new exclusion of a quotient or pair.

~~~sh
python3 -IB binary-unitary-mask-weights.py
~~~

From this directory, pass two decimal bitmasks via `--masks DEFICIENT SECOND` to report the three discrepancy bits and failing half-lags at 53. Use `--support MASK` for a different binary weight-13 unit in the same normalization.
