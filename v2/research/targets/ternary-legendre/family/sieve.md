# A scalar sieve and a final obstruction modulo five

<!-- digest -->
For coprime $p,q\ge2$ with $q>p+2$ and $q\ge2p-14$, the product model with one arbitrary exceptional column per word works exactly at $(7,17)$. The sieve also rules out 2,437 of 3,407 candidate dimensions through $p=301$ in the specified range of its scan. This concerns the product model only.
<!-- /digest -->

## From an infinite range to two profiles

Use [the horizontal identities](product119.md#allowing-an-arbitrary-exceptional-column) and [the notation of the endpoint proof](endpoint.md). Let $l=(2p+3-q)/3$. The hypotheses force $p\equiv1\pmod3$ and $0\le l\le5$.

* At $l=0$ the columns must be constant, giving [exactly the 7 by 17 construction](../beyond/rigidity.md). Coprimality excludes $l=1$.
* At $l=2$ the inequality $q>p+2$ forces $p\ge7$. The [endpoint proof](endpoint.md) excludes this entire line, including a second possible shape at seven.
* At $3\le l\le5$ the [growing exclusion interval](product119.md#a-growing-exclusion-interval) gives $p\le l^2+l+1\le31$. Thus the following small computation exhausts the remaining dimensions.

Rotate each word to make 1 a most frequent exceptional-column symbol. In a column with frequencies $(p-t,u,v)$ put $t=u+v$. The unordered mismatch count is $t(p-t)+uv$. The two counts must sum to $l(p-1)$. Each whole word sum $S_i$ is a negative cube root. For the sieve we need just $s_i=2\Re S_i$ and $n_i=|S_i-c_i|^2$, where $c_i$ is the sum of the exceptional column. Exchanging $u,v$ and conjugating $S_i$ leaves both scalars unchanged, so we may enumerate $u\le v$ separately in each column.

We need positive Eisenstein norms $A_1+A_2=p+1$, each congruent to 1 modulo 3. Test $B_i=n_i/A_i$ for integrality and $B_i\le(q-1)^2$. Finally the compression over shifts $(0,t')$ gives

$$
D=2q(p-1)+2+2p-3(t_1+t_2)-s_1-s_2-p(B_1+B_2)
=2\Re\sum_{i,x} b_i\alpha_i(x)(\overline{\gamma_i(x)}-1).
$$

Indeed the energy is $\sum_{i,x}|b_i\alpha_i(x)+\gamma_i(x)|^2$ and $a_i b_i=S_i-c_i$. The $t_i$ exceptional differences each have magnitude $\sqrt3$, so $|D|\le2\sqrt3(t_1\sqrt{B_1}+t_2\sqrt{B_2})$. For an integer test put $G=D^2-12(t_1^2B_1+t_2^2B_2)$. Reject if $G>0$ and $G^2>576t_1^2t_2^2 B_1B_2$.

Run [sieve.py](sieve.py) with `python3 -IB sieve.py`. It also scans a wider range, all coprime choices with $7\le p\le301$, $p\equiv1\pmod3$, $q=2p+3-3l>p+2$ and $l\ge2$. Of 3,407 dimensions, 2,437 fail these necessary conditions. Only two scalar profiles survive with $l\le5$, up to ordering by the mismatch counts.

| $(p,q)$ | $l$ | $(t_1,t_2)$ | $(s_1,s_2)$ | $(A_1,A_2)$ | $(B_1,B_2)$ |
|---|---|---|---|---|---|
| $(7,11)$ | 2 | $(0,3)$ | $(-2,1)$ | $(4,4)$ | $(16,4)$ |
| $(19,26)$ | 5 | $(0,9)$ | $(-2,1)$ | $(16,4)$ | $(25,25)$ |

The [second shape at seven](endpoint.md#the-second-shape-at-seven) excludes the first row. The table by itself gives necessary conditions only.

## Eliminating 19 by 26

Here $9(19-9)=90=l(p-1)$, so the second column has only one minority symbol. After simultaneous conjugation if needed, write $\gamma_1=1$, $\gamma_2=1+(\omega-1)T$ for an indicator $T$ of size nine. Its ten mismatches at every nonzero shift imply $|T\cap(T+s)|=4$. Also $c_2=10+9\omega$ and $|S_2-c_2|^2=100$ force $S_2=-\omega$. The norm-four row sum may be normalized to $a_2=-2$ by moving a cube-root factor between $\alpha_2$ and $\beta_2$. Then $b_2=-5\omega^2$.

Use unnormalized Fourier transforms on the 19 positions. For $k\ne0$ we have

$$
|\widehat\alpha_1(k)|^2+|\widehat\alpha_2(k)|^2=39,\qquad
|\widehat T(k)|^2=5.
$$

These follow by transforming the row correlation sum (38 at zero and $-1$ elsewhere) and the intersection counts. Summing each word over the second coordinate gives $b_i\alpha_i+\gamma_i$. At horizontal frequency $k\ne0$ their combined squared transform magnitude is $2pq+2=990$, by transforming the original pair at frequency $(k,0)$. The individual square terms already contribute $25\cdot39+3\cdot5=990$. The remaining cross term is

$$2\Re\left[b_2(\bar\omega-1)\widehat\alpha_2(k)\overline{\widehat T(k)}\right]=0.$$

As $b_2(\bar\omega-1)=-5(\omega-\omega^2)$ is purely imaginary and nonzero, the product of the two transforms inside this coefficient is real.

In $R=\mathbb Z[\omega][z]/(z^{19}-1)$ write a word for its coefficient polynomial, $*$ for conjugation and reversal, and $J=\sum_{j=0}^{18}z^j$. Put $X=19\alpha_2-a_2J$ and $W=XT^*$. The transform of $W$ is real at every frequency including zero, where it vanishes. Hence $W=W^*$. Using $XJ=0$ and $TT^*=5+4J$ gives

$$W^2=WW^*=5XX^*.$$

Modulo five the ring is $\mathbb F_{25}[z]/(z^{19}-1)$, since $x^2+x+1$ is irreducible over $\mathbb F_5$. This ring has no nonzero nilpotents because $z^{19}-1$ is square-free there. Thus $5\mid W$ coefficientwise, whence $5\mid XX^*$ in the integral ring. Its constant coefficient is $19(19^2-4)=6783$, a contradiction. This completes the exclusion.
