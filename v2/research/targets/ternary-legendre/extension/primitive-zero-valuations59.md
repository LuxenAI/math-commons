# Lifting a period-59 phase and shift alignment modulo four

The [projective census](singular59-census.md) now excludes the case of singular rows in a physical pair at 59. The conditional calculations below describe the local restrictions.

Among the 177 relative phase rotations and cyclic shifts of a period-59 ternary Legendre pair, **at most one alignment can make the difference vanish modulo four at a primitive place above two**. Such an alignment is possible only when both words already vanish modulo two at that place. If both words are units there, every alignment which matches modulo two has valuation exactly one. No alignment of physical words can match modulo 64 at either primitive place.

## The next binary digit

Let \(K=\mathbb Q(\omega,\zeta_{59})\) and write \(X,Y\) for the physical cube-root polynomials evaluated at \(\zeta_{59}\). The prime 2 is unramified. It has two places in \(K\), each of residue degree 58. Complex conjugation preserves both places since \(2^{29}\) inverts both \(\zeta_{59}\) and \(\omega\) on reduction. At either place the induced conjugation on the residue field is \(b\mapsto b^{2^{29}}\). Write \(v(2)=1\), \(N(x)=x\bar x\), and let \(h=\omega^j\zeta_{59}^a\) run through the 177 alignments. Each has \(N(h)=1\), and their residues are distinct. The physical pair identity gives
\[
                        N(X)+N(Y)=120 .
\]

The row valuations agree. If one row is a unit, the norm identity modulo two forces the other to be a unit. If both vanish modulo two, divide the identity by four. The divided norm sum is 30, so the divided rows are again both units or both divisible by two. The latter would make 30 divisible by four. Hence \(t=v(X)=v(Y)\) is either 0 or 1.

Write \(x=X/2^t\) and \(y=Y/2^t\). An alignment can have \(k=v(Y-hX)>t\) only if the residue of \(h\) equals that of \(y/x\). This happens at most once at a place. At such an alignment put \(y=hx(1+2c)\). Expanding the two norms, then dividing by two, gives
\[
          N(x)\bigl(1+c+\bar c+2N(c)\bigr)=60/4^t .
\]
For \(t=0\), the trace of \(c\) in the residue field is 1. Thus \(c\) is a unit and \(k=1\). For \(t=1\) the residue trace is \(1+N(x)^{-1}\), with the norm here reduced modulo two. All 177 differences then have valuation at least one. At most one can have valuation at least two. If its valuation is \(k\ge3\), then \(c\) is divisible by \(2^{k-2}\) and
\[
                             N(X/2)\equiv15\pmod{2^{k-2}} .
\]
In particular valuation five requires the divided norm to be 7 modulo eight.

In the double-zero case at one place, the other place admits no alignment even modulo two. This follows from the [two-place disjointness argument](primitive-zero-alignments59.md#disjointness-of-the-two-sets-of-alignments). Therefore at most one alignment across both places can match modulo four. If one does, the other 176 all have valuation exactly one at that same place.

## A Hamming-weight bound on higher lifts

Fix an alignment of Hamming distance \(w\). Divide its complex coefficient difference by \(1-\omega\) to obtain a cyclic polynomial \(F\) over the Eisenstein integers. Its \(w\) nonzero coefficients are units of complex absolute value one. The divisor is a unit at either place above 2, so \(v(F(\zeta_{59}))=k\). The sums of the two unaligned rows are the negatives of their deficient letters. Consequently \(\epsilon=|F(1)|^2\) is 0 if those letters match after phase rotation, and 1 otherwise.

The algebraic integer \(F(\zeta_{59})\) is nonzero. Indeed, \(\Phi_{59}\) is irreducible over \(\mathbb Q(\omega)\), since \([\mathbb Q(\zeta_{177}):\mathbb Q(\omega)]=58\). Vanishing would force all 59 coefficients of \(F\) to be equal. Then \(|F(1)|\le1\) forces \(F=0\), which would make the two physical words aligned copies, already [excluded](primitive-zero-alignments59.md#disjointness-of-the-two-sets-of-alignments).

The absolute norm of \(F(\zeta_{59})\) is divisible by \(2^{58k}\). Grouping its embeddings in complex-conjugate pairs gives the product of \(|F(\zeta_{59}^j)|^2\) over \(1\le j\le58\). Parseval and the arithmetic-geometric mean inequality give
\[
       2^{58k}\ \le\ |N_{K/\mathbb Q}(F(\zeta_{59}))|
                    \ \le\ \left(\frac{59w-\epsilon}{58}\right)^{58}.
\]
Since \(w\le59\), this implies \(k\le5\). Matching modulo 32 requires at least 32 changed positions.

For the phase aligning the deficient letters, \(F(1)=0\) exactly, so \(Z-1\) divides \(F\) over the Eisenstein integers. The absolute norm of \(1-\zeta_{59}\) in \(K\) is \(59^2\). This odd factor strengthens the bound to
\[
                 59^{1/29}\,2^k \le \frac{59w}{58}.
\]
For this phase a match modulo 16 requires at least 19 changes, and a match modulo 32 requires at least 37 changes. The control compares integer powers at both thresholds.

## Arithmetic control

The [control](primitive-zero-valuations59.py) constructs both lifts of the alphabet in \((\mathbb Z/256)[z]/\Phi_p(z)\). At period 11, three genuine pairs satisfy the integer lag targets. For each pair the control checks both places and all 33 alignments. Two place/alignment combinations have valuation one and the other 64 have valuation zero. At period 59, three pairs of local Eisenstein integers with norm sum 120 realize exceptional valuations 1, 2 and 3. These exercise both values of \(t\) and the divided norm congruence. Existence of a physical pair at period 59 remains open.

~~~sh
python3 -IB primitive-zero-valuations59.py
~~~
