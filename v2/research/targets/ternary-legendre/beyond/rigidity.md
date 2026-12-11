# Rigidity of a product with one constant column

<!-- digest -->
Among coprime dimensions $p,q\ge2$, the construction below works exactly at $(p,q)=(7,17)$.
The two words may use different factors. Each has one constant column and factors as a product off that column.
The [length-119 example](README.md) proves existence. The necessity proof uses only elementary correlation and Eisenstein-integer identities.
<!-- /digest -->

**Theorem.** Identify cyclic positions with $\mathbb Z_p\times\mathbb Z_q$ by the Chinese remainder theorem, where $p,q\ge2$ are coprime integers. Consider two words over the cube roots of unity. Suppose each, after independently translating the column index and multiplying by a cube root, has the form

$$
 A_i(x,y)=\begin{cases}
 1 & y=0,\\
 \alpha_i(x)\beta_i(y) & y\ne0,
 \end{cases}
 \qquad i=1,2,
$$

where the factors take cube-root values on the indicated domains. Such a ternary Legendre pair exists if and only if $p=7$ and $q=17$.

The hypothesis includes arbitrary rank-one arrays off the distinguished column. Indeed, a nonzero column can serve as $\alpha_i$, and the ratios to that column are cube roots. Only the main theorem of this note concerns the product restriction. For the general problem see [Conjecture 10](https://arxiv.org/pdf/2611.31067v1#page=13).

## 1. Two possible aspect ratios

Set $\beta_i(0)=0$. Write $C_X(t)=\sum_j X_j\overline{X_{j+t}}$, $a_i=\sum_x\alpha_i(x)$, $b_i=\sum_y\beta_i(y)$ and $S_i=\sum_{x,y}A_i(x,y)=p+a_i b_i$. The assumed normalizations preserve all correlations. Summing them over all shifts gives $|S_1|^2+|S_2|^2=2$.

We use $\omega=e^{2\pi i/3}$ and the ring $\mathbb Z[\omega]$. Reduction modulo $1-\omega$ replaces $\omega$ by 1 in $\mathbb F_3$. Reducing any nonzero-shift equation gives $2pq\equiv-2\pmod3$, so $pq\equiv-1\pmod3$. In particular $S_i$ and $a_i$ are nonzero. Their squared magnitudes are positive integers. Thus $|S_i|=1$ for each $i$.

At a shift $(s,0)$ with $s\ne0$ the pair equation reads

$$
 C_{\alpha_1}(s)+C_{\alpha_2}(s)=-m,
 \qquad m=\frac{2(p+1)}{q-1}.
$$

A rational element of $\mathbb Z[\omega]$ is an integer. Hence $m$ is a positive integer, and reduction modulo $1-\omega$ gives $m\equiv p\pmod3$. Summing over $s$ gives

$$ |a_1|^2+|a_2|^2=2p-m(p-1)\ge2. $$

Therefore $m\in\{1,2\}$.

## 2. Each punctured factor has zero sidelobes

Neither $C_{\alpha_i}(s)$ is constant on $s\ne0$ when $m=1$. A constant would be real by reversal, hence integral, with value $(|a_i|^2-p)/(p-1)\ge-1$. The two constants would sum to $-1$, forcing the values $0,-1$. Both must be congruent to $p\equiv1\pmod3$, a contradiction.

For $t\ne0$ and all $s$ expand the pair equation as

$$
 \sum_{i=1}^2 C_{\alpha_i}(s)C_{\beta_i}(t)+D(t)=-2,
 \qquad
 D(t)=\sum_{i=1}^2\left(a_i\beta_i(-t)+\overline{a_i\beta_i(t)}\right).
$$

If $m=1$, subtracting two unequal nonzero-$s$ rows forces $C_{\beta_1}(t)=C_{\beta_2}(t)$. Comparing $s=0$ to $s\ne0$ forces this common value to vanish. Thus $D(t)=-2$, and $|b_i|^2=q-1$ follows by summing over $t$.

If $m=2$, then $q=p+2$ and $|a_1|=|a_2|=1$. Sum the displayed equation over $s$ and subtract $p$ times its row at $s=0$. This gives $(1-p^2)(C_{\beta_1}(t)+C_{\beta_2}(t))=0$. Hence $|b_1|^2+|b_2|^2=2(q-1)=2(p+1)$. On the other hand, $|b_i|=|S_i-p|\ge p-1$. For $p>3$ this contradicts $(p-1)^2\le p+1$. The smaller possibilities are excluded by $p\equiv2\pmod3$ and $\gcd(p,p+2)=1$.

Consequently $m=1$, $q=2p+3$, and

$$
 |a_i|^2=\frac{|S_i-p|^2}{2(p+1)}\le\frac{p+1}{2}.
$$

Since these two squared magnitudes sum to $p+1$, equality holds for each. Put $R=|a_1|=|a_2|=\sqrt{(p+1)/2}$.

## 3. A trace obstruction

Suppose $R>2$. Every $\beta_i$ uses all three symbols away from zero. A sum of $q-1$ terms using only two cube roots has magnitude at least $(q-1)/2$, by projection onto their angle bisector. But $|b_i|=\sqrt{q-1}$ and $q-1=4R^2>4$.

Define the three integer traces
$$ T_i(j)=2\operatorname{Re}(a_i\omega^j),\qquad j\in\mathbb Z_3. $$
They sum to zero for each $i$. Each is congruent to $2p\equiv2\pmod3$, so each is nonzero.

For a fixed $t\ne0$ put $\beta_i(-t)=\omega^{r_i}$ and $\beta_i(t)=\omega^{s_i}$. The $i$th contribution to $D(t)$ equals

$$ \omega^{(r_i-s_i)/2} T_i((r_i+s_i)/2), $$

where division by two takes place in $\mathbb Z_3$. For their sum to be $-2$, either both contributions are real or their directions must be $\omega,\omega^2$ in some order, with both traces equal to 2. This follows by equating imaginary and real parts and using the nonzero traces.

Suppose the second case occurs anywhere. Each trace triple then contains 2. Rotating $a_i$ to have real part 1 writes it as $1+k_i\sqrt{-3}$ for an integer $k_i$, because an Eisenstein integer of trace 2 has even coefficient of $\omega$. The three traces are $2,-1+3k_i,-1-3k_i$. Since $R>2$, $|k_i|\ge2$. In particular 2 occurs once and $-4$ never occurs.

In a nonreal row the index of trace 2 is the midpoint of two different residues modulo 3, hence the third residue. Neither symbol of that row uses this index. In a real row a trace 2 would require a trace $-4$ in the other word. Thus each $\beta_i$ omits its trace-2 symbol altogether, a contradiction.

All rows are therefore real. Each $\beta_i$ takes all three symbols, so the sets of distinct trace values obey
$$ \{T_2(j):j\in\mathbb Z_3\}=\{-2-T_1(j):j\in\mathbb Z_3\}. $$
With three distinct values the two sides would sum to 0 and $-6$. With repeated values, a trace triple has the form $(2r,-r,-r)$ up to permutation, where $|r|=R$. Indeed, equal real projections in two directions imply that a rotation of $a_i$ is real. A singleton set of values would force all traces to vanish. Both two-value sets must have the same $r$, since their $r$ values have the same magnitude and satisfy $r\equiv1\pmod3$. Summing the two distinct entries on each side gives $r=-4-r$, also impossible for $R>2$.

We conclude $R\le2$. Thus $p\le7$, $p$ is odd because $(p+1)/2$ is integral, and $p\equiv1\pmod3$. With $p\ge2$ this leaves exactly $p=7$, $q=17$. The [explicit construction](README.md) attains these dimensions.

## 4. The surviving products form one orbit

**Finite classification.** With each distinguished column at zero and filled with ones, there are exactly 784 ordered pairs at $(p,q)=(7,17)$. They form one orbit under common unit decimation, independent translations in the row coordinate, and exchange of the two words.

At these dimensions $|a_i|^2=4$. The Eisenstein integers of norm four are $\pm2\omega^j$ (solve $x^2-xy+y^2=4$), and $a_i\equiv7\equiv1\bmod(1-\omega)$ selects the negative sign. Moving a cube-root factor between $\alpha_i$ and $\beta_i$ gives $a_i=-2$. This fixes each factorization uniquely since its only ambiguity was that scalar. Equality in $|S_i-7|\le8$ implies $S_i=-1$, so $b_i=4$.

Hence the exponent counts of $\alpha_i$ are $(1,3,3)$, and those of $\beta_i$ away from zero are $(8,4,4)$. The pair conditions now separate completely.

1. Out of $7\binom63=140$ row words, enumerate all ordered pairs with combined difference counts $(4,5,5)$ at shifts 1 through 3. The other shifts follow by conjugation. This gives $C_{\alpha_1}+C_{\alpha_2}=-1$ off zero. Exactly 98 ordered pairs pass.
2. Among $\binom{16}4\binom{12}4=900{,}900$ column words, require counts $(5,5,5)$ at shifts 1 through 8, ignoring products involving the punctured position. Exactly four words pass. At each nonzero $t$, the four values $\beta_i(-t),\overline{\beta_i(t)}$ for $i=1,2$ must sum to 1 by $D(t)=-2$. Their exponent counts must therefore be $(2,1,1)$. Exactly eight ordered column pairs pass.
3. Every combination works by the expansions above, giving $98\cdot8=784$ ordered pairs. Generate the orbit of the displayed construction by replacing $x$ with $ux+c_i$ and $y$ with $vy$, where $u,v$ independently range over the units modulo 7 and 17 and the two $c_i$ range independently modulo 7. Also allow component exchange. The replay checks equality of the two sets of factorizations. The Chinese remainder theorem realizes each common $(u,v)$ as a single cyclic unit.

Run `python3 -IB classify.py` here for the [classification replay](classify.py). Its enumeration is confined to the product model in the theorem.
