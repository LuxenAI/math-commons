# An analytical classification at length 119

<!-- digest -->
A multiplier argument over the Eisenstein integers and a seven-point difference count give the 784 ordered pairs in the [product model](../beyond/rigidity.md) without enumerating words. The multiplier lemma applies at every odd cyclic length with power-of-two energy. The [extended classification](sieve.md) allows the exceptional columns to vary for $q>p+2$ and $q\ge2p-14$.
<!-- /digest -->

Adopt the model and notation of [the rigidity theorem, Sections 1–3](../beyond/rigidity.md). At $(p,q)=(7,17)$ it gives $|a_i|=2$, $S_i=-1$ and $C_{\beta_i}(t)=0$ for $t\ne0$. The only Eisenstein integers of norm four congruent to 1 modulo $1-\omega$ are $-2\omega^j$, as follows from $x^2-xy+y^2=4$. Moving a cube-root factor between the row and column therefore uniquely normalizes $a_i=-2$, $b_i=4$. Each row has symbol counts $(1,3,3)$ and each column factor has counts $(8,4,4)$ off its zero coefficient.

## A doubling lemma

Let $m$ be odd and $R=\mathbb Z[\omega][z]/(z^m-1)$. Write $*$ for simultaneous coefficient conjugation and $z\mapsto z^{-1}$. Let $\sigma$ conjugate coefficients and send $z$ to $z^2$. These are commuting automorphisms. If $X X^*=2^e$ in $R$ for an integer $e\ge0$, then

$$\sigma(X)=\eta z^d X$$

for a sixth root of unity $\eta$ and a residue $d$ modulo $m$.

For each $i\ge0$ set $Z_i=\sigma^i(X)X^*$. Choose $k$ as the minimum exponent of 2 dividing all coefficients of $Z_i$, minimized across $i$. In other words, $2^k$ divides every $Z_i$ and some $Y=Z_i/2^k$ has nonzero reduction modulo two. We have $k\le e$ from $Z_0=2^e$. The ring $R/2R$ is $\mathbb F_4[z]/(z^m-1)$, since $x^2+x+1$ is irreducible over $\mathbb F_2$. It has no nonzero nilpotents because $m$ is odd and $z^m-1$ has no repeated factors. The map $\sigma$ reduces to squaring. Consequently $Y\sigma^i(Y)$ reduces to a nonzero power $Y^{1+2^i}$. But

$$Z_i\sigma^i(Z_i)=2^e Z_{2i}.$$

The left side has exact divisibility $2^{2k}$ and the right side is divisible by $2^{e+k}$. Thus $k=e$. It follows that $V=Z_1/2^e$ lies in $R$ and satisfies $VV^*=1$. The constant coefficient gives a sum of nonnegative integer norms equal to one. Exactly one coefficient is a unit, so $V=\eta z^d$. Multiplying by $X$ gives the assertion.

## Column factors

Apply the lemma with $m=17$, $X=\sum_j\beta_i(j)z^j$ and $e=4$. The perfect periodic correlations give $XX^*=16$. Both $X$ and $\sigma(X)$ have their unique zero coefficient at 0, forcing $d=0$. Evaluating at 1 gives $\eta=1$ because the sum is 4. Hence

$$\beta_i(2j)=\overline{\beta_i(j)}.$$

The nonzero positions split into two cycles of length eight, $H=\langle 2\rangle$ and $3H$. Each cycle is constant 1 or alternates between $\omega$ and $\omega^2$. The counts require one of each. Because $-1=2^4$ the words are even. Therefore $D(t)=-2$ is equivalent to $\operatorname{Re}(\beta_1(t)+\beta_2(t))=1/2$. The constant cycles must be opposite, leaving $2\cdot2\cdot2=8$ ordered column pairs.

All four possible individual column words have zero correlation off zero. For instance, take the word constant 1 on $H$ and set $\beta(3\cdot 2^j)=\omega^{(-1)^j}$. At shifts 1 and 3 the counts of phase differences among the 15 nonzero products are $(5,5,5)$ in each case. Doubling the shift conjugates the correlation, covering both cycles. Decimation by units gives the other choices.

## Row factors

Translate each row to put its unique symbol 1 at index zero. Write

$$\alpha_i(x)=-\tfrac12+\tfrac32\mathbf1_{x=0}+\tfrac{\sqrt{-3}}2 r_i(x),$$

where $r_i(0)=0$ and on nonzero positions each of $1,-1$ occurs three times. In $C_{\alpha_i}(s)$ the imaginary part is proportional to $r_i(-s)-r_i(s)$ with the same nonzero factor for both rows. The real pair sum implies that on each opposite pair $\{s,-s\}$ the rows are either both constant, or both mixed with opposite orientations.

There are one or three mixed pairs by parity. With three, $r_2=-r_1$. With one, the other two opposite pairs in each row have opposite constant signs, so $r_2$ is either $-r_1$ or $r_1(-x)$. In every case the two rows have identical match counts at every shift. The combined count of matches is 4 because the sum of their correlations is $-1$. Thus each row has two matches at each nonzero shift.

Let $T$ be the three positions where $r_1=1$. For $s\ne0$, put $N(s)=|T\cap(T-s)|$. Counting the matches from $T$ and the complement of $T\cup\{0\}$ yields

$$2=2N(s)-1+\mathbf1_T(s)+\mathbf1_T(-s).$$

Therefore $T$ meets each opposite pair once and $N(s)=1$. The choices are precisely the nonzero squares $\{1,2,4\}$ and their negatives. Indeed, after negating if necessary a different choice would contain two squares and one nonsquare. Multiplication by a square cycles the three squares, so we could arrange $T=\{1,2,3\}$, which repeats a difference. The squares themselves have all six distinct nonzero differences. The second row uses the opposite signs. This gives $2\cdot7^2=98$ ordered rows with translations restored.

## Count and equivalence

The independent choices give $98\cdot8=784$ ordered pairs with the distinguished columns centered and filled with ones. They form one orbit under independent row translations, common unit decimation and component exchange. To see this, first arrange which column is constant on $H$ by exchanging components. Decimating the column index by 3 and exchanging the components preserves this assignment. Its square decimates by $9=2^7\pmod{17}$, reversing both alternating orientations. Thus every orientation pair has period four, exhausting all four choices. A common row decimation by a nonsquare can then reverse both row signs at will. The Chinese remainder theorem permits these two decimations independently. Compare [the computational replay](../beyond/classify.py).

## Allowing an arbitrary exceptional column

There is a wider regime in which the same classification applies. Keep the product $\alpha_i(x)\beta_i(y)$ for $y\ne0$ but allow an arbitrary ternary column $\gamma_i(x)$ at zero in each word. Assume $p,q\ge2$ are coprime. For $q>p+2$ we obtain

$$p\equiv1\pmod3,\quad q\le2p+3,\quad
\sum_i C_{\alpha_i}(s)=-1,\quad
\sum_i C_{\gamma_i}(s)=q-3\qquad(s\ne0).$$

In particular, for **all $q\ge2p-2$** the only possible dimensions are $(7,17)$, and both exceptional columns must be constant. This statement includes the small dimensions treated below.

**Proof for $q>p+2$.** Put $L=2p+2$, $R=q-1$, $E(s)=2+\sum_i C_{\gamma_i}(s)$ and $F(s)=\sum_i C_{\alpha_i}(s)$. At a nonzero horizontal shift the equation gives $E(s)=-R F(s)$. Since $E$ is a sum of $L$ cube roots, $|F|\le L/R<2$. Reduction modulo $1-\omega$ gives $F\equiv2p\ne0$ because $pq\equiv-1\pmod3$. An Eisenstein norm below 4 and prime to 3 must be 1. Thus $F$ is a unit.

If $p\equiv2\pmod3$, then $F$ is a cube root. Projecting $E=-RF$ in the direction $F$ gives $-R<-L/2$, impossible because each summand projects to at least $-1/2$. Hence $p\equiv1\pmod3$, $F$ is a negative cube root, and $E=R\omega^{j(s)}$. Necessarily $R\le L$.

To prove $j(s)=0$, place the two exceptional columns on two disjoint copies of $\mathbb Z_p$ and adjoin two positions fixed by translation. At these last positions place the symbol 1. Then $E(s)$ is the sum of the $L$ ratios of symbols to their translates. Exactly $2(L-R)/3<L/3$ ratios differ from $\omega^{j(s)}$, by taking real parts after rotation. Set $j(0)=0$, which has zero exceptions. For shifts $s,t,s+t$, fewer than $L$ positions in total fail one of the three predictions, using the second prediction at the position translated by $s$. At a position where all three hold, the first two ratios multiply to the third. Thus $j$ is a homomorphism to $\mathbb Z_3$. It vanishes since $3\nmid p$. This proves both formulas.

**Consequence near the upper endpoint.** For $p\ge5$ and $q\ge2p-2$, the preceding argument applies. The allowed values satisfy $q\equiv-1\pmod3$, so only $2p+3$ and $2p$ can occur in this range. Coprimality excludes $2p$. At equality $E=L$, every ratio is 1 and the columns are constant. Apply the original rigidity theorem. For $p=4$ the extra boundary $q=6$ violates coprimality, and the same argument handles $q>6$. The case $p=3$ violates $pq\equiv-1\pmod3$. For $p=2$ the only admissible $q$ below 5 would have to be odd and congruent to 1 modulo 3, which is impossible. The product at $(7,17)$ attains the bound.

## A growing exclusion interval

Still allow arbitrary exceptional columns and suppose $q>p+2$. Write $q=2p+3-3l$ with $l$ a nonnegative integer, as forced above. For $l\ge3$ we have the necessary condition

$$p\le l^2+l+1.$$

At equality, one exceptional column is constant. The other uses just two symbols, and the positions of its minority symbol form a cyclic $(l^2+l+1,l+1,1)$ difference set. This is a necessary structure. It leaves the mixed shifts to check.

Indeed, the horizontal equations give exactly $2l$ mismatches across the two exceptional columns at each nonzero shift. Count unordered pairs of unequal symbols within each column and sum over both. The total is $l(p-1)$. In column $i$ let a most frequent symbol occur $p-t_i$ times, and let the other two frequencies be $u_i,v_i$ with $u_i+v_i=t_i$. Set $t=t_1+t_2$. The number contributed by this column is

$$m_i=t_i(p-t_i)+u_i v_i=t_i(p-1)-\big(t_i(t_i-1)-u_i v_i\big).$$

The subtracted quantity is nonnegative and is positive when $t_i\ge2$, since $u_iv_i\le t_i^2/4$. Therefore $t\ge l$, with equality requiring $t_i\le1$ for both columns. This forces $t\ge l+1$ for $l\ge3$. Also $2m_i=p^2-\sum f^2\ge p^2-p(p-t_i)=pt_i$, where $f$ runs over the three frequencies. Hence $t<2l$.

If $p\ge l^2+l+1$, the function $z(p-z)$ strictly increases on the interval $[l+1,2l-1]$ since $p>4l-2$. Thus

$$l(p-1)=m_1+m_2\ge t(p-t)\ge(l+1)(p-l-1).$$

Rearrangement gives the claim. At equality we must have $t=l+1$, $t_1t_2=0$ and $u_i v_i=0$ for each column. For a minority set $T$ of size $l+1$ the mismatch count at $s$ is $2(|T|-|T\cap(T+s)|)$. It equals $2l$ for every nonzero $s$, so every nonzero difference occurs exactly once.

Consequently for each fixed $l\ge3$ only finitely many dimensions survive. At $l=3$, the boundary dimensions are $(13,20)$, with the four-point set $\{0,1,3,9\}$ satisfying the difference test modulo 13.
