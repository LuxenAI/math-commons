# Arithmetic restrictions at seventeen columns

<!-- digest -->
For the [arbitrary exceptional-column model at $q=17$](short-columns.md#3-the-two-punctured-factors-at-equality), the known solution at $p=7$ is the only one with **at most two distinct prime factors of $p$**, and the only square-free one with **at most three**. The [stronger projection test](projection.md) raises the lower bound on any other row count above $8\cdot10^{16}$. We also restrict the primitive horizontal spectrum when $p$ has at most seven distinct prime factors. These are necessary conditions in this model.
<!-- /digest -->

## Row sums and spectrum

Use the [factor classification](short-columns.md#3-the-two-punctured-factors-at-equality) and normalize the whole sum of each word to $-1$ by multiplying both $\alpha_i,\gamma_i$ by the same cube root. Write $a_i=\sum_x\alpha_i(x)$ and $c_i=\sum_x\gamma_i(x)$. Since $b_i=4$ and all horizontal cross-correlations equal $-2$,

$$
 4a_i+c_i=-1,\qquad a_i\overline{c_i}=-2p.
$$

Thus $a_i$ is real, hence an integer, and $4a_i^2+a_i=2p$ forces it to be even. The two rows must give the same integer since the two roots of this quadratic sum to $-1/4$. Write $a_i=2u$, $k=|u|$, $d=|8u+1|$, so

$$
 p=u(8u+1)=kd,\qquad d=8k\pm1,\qquad
 |c_i|=d,\quad \gcd(k,d)=1.
$$

At a horizontal character of nontrivial order $m\mid p$ put $X_i=|\widehat\alpha_i|^2$ and $Y_i=|\widehat\gamma_i|^2$, using unnormalized transforms. Transform the cross-correlations and the horizontal shift equation $16\sum_i C_{\alpha_i}(s)+\sum_i C_{\gamma_i}(s)=-2$ for $s\ne0$. This gives

$$
 X_iY_i=0,\qquad 16(X_1+X_2)+Y_1+Y_2=L:=2(17p+1). \tag{1}
$$

An individual transform vanishes either everywhere or nowhere on a given order, since $3\nmid p$ and the automorphisms of the $m$-th roots of unity extend while fixing $\omega$ by the Chinese remainder theorem. We call a transform **active** on that order when it is nonzero there.

## Prime powers and mixed orders

If a transform vanishes at order $r^h$ for a prime $r$, its coefficient sum is divisible by $r$ in $\mathbb Z[\omega]$. Indeed its polynomial is divisible by the monic cyclotomic polynomial $\Phi_{r^h}$, whose irreducibility over $\mathbb Q(\omega)$ follows from the same automorphisms, and $\Phi_{r^h}(1)=r$. The integer $d$ is odd and coprime to $2k$. Hence:

* On any nontrivial prime power dividing $d$, both $\alpha_i$ are active and both $\gamma_i$ vanish. The rational algebraic integer $X_1+X_2=L/16=(17p+1)/8$ is integral. Such a prime power exists because $d\ge7$. Therefore $p\equiv7\pmod8$.
* On any nontrivial prime power dividing $k$, both $\gamma_i$ are active and both $\alpha_i$ vanish.

Since $17p\equiv-1\pmod3$, we have $p\equiv7\pmod{24}$. It follows by reducing $u(8u+1)$ modulo 8 and 3 that $u\equiv-1\pmod{24}$. Thus either $u=-1$, giving $p=7$, or $k\ge23$ and $p\ge23\cdot185=4255$. From now on assume $p\ne7$.

At every order $r^h s^j$ with $r^h\mid d$, $s^j\mid k$ nontrivial prime powers, **exactly one $\alpha$ and the opposite $\gamma$ are active**. If both $\gamma_i$ vanished, evaluate the two transform polynomials at a product of primitive roots of the indicated orders and reduce modulo a prime ideal over $r$. The $r^h$-th root becomes 1 in characteristic $r$, so both $\gamma_i$ transforms at the chosen $s^j$-th root vanish modulo that ideal. Their squared magnitudes sum to $L$ by (1) at order $s^j$, impossible since $L\equiv2\pmod r$ and $r$ is odd. Likewise if both $\alpha_i$ vanished, reduction over $s$ contradicts $16(X_1+X_2)=L$ at order $r^h$. Equation (1) now forces the assertion.

## Two bounds on the support

For $p$ with at most seven distinct prime factors **both $\alpha_i$ are active at order $p$**. This sharpens the five-prime restriction in commit `3ce55458` by summing the energy of a row and the opposite exceptional column.

Indeed $64k^2+d^2=64u^2+(8u+1)^2=16p+1$ for either sign of $u$. Parseval therefore gives the exact budget for $i\ne j$:

$$
 \sum_{\chi\ne1}(16X_j(\chi)+Y_i(\chi))
 =16(p^2-4k^2)+p^2-d^2
 =17p^2-16p-1=\frac{(p-1)L}{2}.
$$

If both rows were absent at primitive order, then $\varphi(p)L\le2(p^2-d^2)$ by the combined exceptional-column budget. If only $\alpha_i$ were absent there, then $Y_j=0$ and $16X_j+Y_i=L$ at each primitive character. In either case $\varphi(p)\le(p-1)/2$. This is impossible because $2,3,17\nmid p$ and

$$
 \frac{\varphi(p)}p\ge
 \prod_{r\in\{5,7,11,13,19,23,29\}}(1-1/r)>\frac12.
$$

When $p$ has only two distinct prime factors, $k,d$ must each be nontrivial prime powers. The mixed-order assertion at $m=p$ contradicts this support claim. A prime power $p$ itself cannot split into these two coprime factors.

A second bound applies for every $p\ne7$. If $\gamma_i$ has period $p/h$ then at most $p/h-1$ nonzero frequencies can be active, so

$$
 p^2-d^2\le(p/h-1)L,\qquad
 h<\frac{34+2/p}{1-1/k^2}<35.
$$

In particular a period $k$ is impossible.

## Three distinct primes with square-free product

Assume $p$ has this form. Both $\gamma_i$ vanish at primitive order $p$ by the support claim. We index positions by their three prime coordinates. A word whose transform is supported on characters involving only specified subsets of coordinates is a sum of functions on those subsets, by Fourier inversion.

We use a simple fact about the cube-root alphabet. A word of the form $f(x)+g(y)$ must have one summand constant. Otherwise a fixed nonzero difference between two values of $f$ can be realized by two different ordered pairs of cube roots, by varying $g$. The six nonzero ordered differences are distinct.

### Case 1. $d$ is prime, $k=bc$

The orders $bd,cd$ each have exactly one active $\gamma$. If it were the same word at both orders, the other would have period $k$, since the orders $d$ and $bcd$ are also absent. Thus the two orders go to opposite words.

Each $\gamma_i$ must be active at order $bc$ as well. For the word active at $bd$, absence at $bc$ would leave only orders $1,b,c,bd$, giving $f(x_b,x_d)+g(x_c)$ with both summands varying by activity at $bd$ and $c$. The other word works identically with $b,c$ exchanged.

At a character of order $bc$, take the partial transform over $x_b,x_c$ with $x_d$ fixed. It is independent of $x_d$ because the primitive $bcd$ transform vanishes. The full transform is therefore $d$ times an algebraic integer. Both $Y_i$ are divisible by $d^2$, yet $Y_1+Y_2=L$ by (1), impossible modulo $d$.

### Case 2. $k=a$ is prime, $d=bc$

The orders $ab,ac$ again go to opposite $\gamma$ words. Otherwise the other word would have only orders $1,a,bc$ available, with $a$ active. The cube-root fact forces period $a$, already excluded.

The word active at $ab$ has the form $f(x_a,x_b)+g(x_b,x_c)$. For each fixed $x_b$, its average over $x_a,x_c$ is $c_i/p=\pm1/a$, since order $b$ is absent. If this slice depended only on $x_c$, its average times $c$ would be an Eisenstein integer, whereas $\pm c/a$ is not an integer. The slice therefore varies with $x_a$. The cube-root fact forces independence from $x_c$ on each slice. This word has period $ab$ and the other has period $ac$. The period bound gives $b,c\le34$.

With $a$ prime and $a\ge23$, $d=8a\pm1=bc$ and $ad\equiv7\pmod{24}$ leave just $(a,b,c)=(47,13,29)$ up to exchange. Here is the full arithmetic check.

```python
from itertools import combinations
from math import isqrt

def prime(x):
    return x > 1 and all(x % t for t in range(2, isqrt(x)+1))

primes = [r for r in range(5, 35) if prime(r)]
answer = [(a, b, c) for b, c in combinations(primes, 2)
          for a in range(23, (b*c+1)//8 + 1)
          if prime(a) and abs(b*c-8*a) == 1 and a*b*c % 24 == 7]
assert answer == [(47, 13, 29)]
```

At order 47 let $X,Y$ be the squared magnitudes of the transforms of the respective period blocks, omitting repetitions. Equation (1) gives

$$29^2 X+13^2 Y=602448.$$

Each of $X,Y$ is divisible by 3 among algebraic integers. Indeed each block transform at a nontrivial character is unchanged if 1 is subtracted from every symbol, making all coefficients divisible by $1-\omega$. Its conjugate supplies the other factor.

Since $29^2\cdot158\equiv602448/3\pmod{13^2}$, the number $T=(X/3-158)/169$ is an algebraic integer by Bézout. Every conjugate of $X$ and $Y$ is nonnegative since each is a product with its complex conjugate in a cyclotomic field. Thus every conjugate of $T$ lies in

$$
 \left[-\frac{158}{169},\ \frac{602448/(3\cdot29^2)-158}{169}\right]\subset(-1,1).
$$

Its integral norm forces $T=0$, giving $X=474$. Reducing at a prime over 47 sends the character to 1, so $X$ reduces to the squared block sum $13^2$ since the whole sum was $\pm13\cdot29$. But $474\not\equiv13^2\pmod{47}$. This contradiction completes the three-prime proof.

The [projection argument](projection.md) excludes any further row count with fewer than two distinct primes in either factor. The [four-prime argument](composite.md) excludes the two-by-two split as well. Existence with more prime factors remains open.
