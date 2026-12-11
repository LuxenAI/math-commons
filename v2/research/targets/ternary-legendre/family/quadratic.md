# Excluding a narrow range for all four mixed blocks

<!-- digest -->
Suppose the [seventeen-column model](alternate.md) has another solution and $d=UV$ has two distinct prime divisors. With $A<B$ the two assignment groups, $U>V$ the full prime powers, and $W=(17p+1)/24$, we prove that the four mixed blocks cannot all have constant powers. Consequently **$W/(A^2 V^2)\ge\sqrt5$**. In particular $B/V>0.628$ and $(B/A)(U/V)>3.156$. The [interpolation proof](interpolation.md) uses the four congruences below to exclude the remaining range. The finite step checks a bounded list of dimensionless ratios using rational arithmetic.
<!-- /digest -->

Use [the mixed-block analysis](alternate.md#a-quadratic-bound-when-d-has-two-prime-divisors) with $p=kd$, $k=AB$, $d=UV=8k+e$, $e\in\{-1,1\}$, $k\equiv-e\pmod{24}$. All four factors are pairwise coprime, odd and prime to 3. We use $k>10^8$ and $V>5504$ from [the preceding restrictions](alternate.md). Set

$$
 r=B/A>1,\qquad w=U/V>1.
$$

The widths are governed by the identity

$$
 \frac{W}{A^2V^2}=\frac{17+1/p}{24}\,rw. \tag{1}
$$

## A sufficient condition for constant powers

First suppose $W/(A^2V^2)<\sqrt5$. We show that every mixed block then has constant powers.

We need a short fact about algebraic integers. If all conjugates are real and their span (maximum minus minimum) is strictly below $\sqrt5$, then the number is an ordinary integer. Subtract an integer nearest to the midpoint of their interval, making the conjugates of the result $x$ have modulus strictly below $(1+\sqrt5)/2$. The roots of $z^2-xz+1$ are algebraic integers all of whose conjugates have modulus 1. Each is a root of unity, since the positive powers have bounded degree and their monic minimal polynomials have bounded integer coefficients by the elementary symmetric formulas. Two powers must coincide.

Thus $x$ is the sum of a primitive $N$-th root and its reciprocal. Its conjugates include $2\cos(2\pi/N)$, so $N<10$ as $2\cos(\pi/5)=(1+\sqrt5)/2$. For $N=5,7,9$ the exponent $(N-1)/2$ gives a conjugate at most $-(1+\sqrt5)/2$. For $N=8$ the span is $2\sqrt2$. The other orders below 10 give integers, as required.

Choose one of the two groups $P\in\{A,B\}$, put $Q=k/P$, and take one of the prime powers $D\in\{U,V\}$, with $E=d/D$. For each full prime power $S\mid P$, on the block $SD$ the active ordinary and exceptional transforms $F,G$ obey

$$
 x=|F|^2/(3Q^2),\qquad y=|G|^2/(48E^2),\qquad
 Q^2x+E^2y=W.
$$

Both are algebraic integers by [the mixed-block divisibility proof](alternate.md#freezing-the-powers-on-sv), applied with these labels. Explicitly, extensions by every prime power in $Q$ have only exceptional transforms, and extensions by $E$ have only ordinary transforms. The mixed energy equation further gives divisibility of $|G|^2$ by 16.

Choose the least nonnegative residue $c$ of $W/Q^2$ modulo $E^2$. Then $(x-c)/E^2$ is an algebraic integer by coprimality. Its conjugates lie in an interval of width at most
$$W/(Q^2 E^2)\le W/(A^2V^2)<\sqrt5,$$
since all conjugates of the powers are nonnegative. Therefore $x$ is a rational integer and so is $y$. Any two choices of $x$ for the same $P,D$ differ by $nE^2$ with $n\in\{0,\pm1,\pm2\}$, and the corresponding $y$ differ by $-nQ^2$.

For a fixed $S$, changes of exponent or choice of character cannot change these powers. At a fixed order this follows from conjugacy. When changing only the exponent of a prime $\ell$ of $SD$, reduce at a prime ideal over $\ell$, keeping the other root fixed. Both squared powers $|F|^2$ reduce to the same number because the $\ell$-power roots reduce to 1. Their difference is $3Q^2 n E^2$. All factors other than $n$ are prime to $\ell\ge5$, forcing $n=0$. This connects all positive exponent levels.

Fixing a nontrivial $S$ character and summing $|F|^2$ over all $D$ characters now gives $D\mid x$, since the term at trivial $D$ is zero and the other $D-1$ terms coincide. This is orthogonality of characters applied to a squared transform. Thus changing $S$ within $P$ cannot change $x$ either, since $D\mid nE^2$ forces $n=0$. With a fixed nontrivial $D$ character the analogous sum of $|G|^2$ over $S$ gives $S\mid y$ for every $S$ in $P$, hence $P\mid y$. All four blocks consequently have positive integers $a_{PD},b_{PD}$ such that

$$
 W=Q^2 D a_{PD}+E^2 P b_{PD}. \tag{2}
$$

## Four compatible congruences

From here on we assume only that all four blocks have constant powers, without any width hypothesis. Under this assumption the same orthogonality argument gives (2).

For $P=A,B$ define $z_P$ by
$$
 3(Va_{PV}+Ua_{PU})=8P^2+z_P d.
$$
This is integral: reducing $24W=17p+1$ modulo $U$ in the $PV$ equation gives $24Q^2Va_{PV}\equiv1\equiv64P^2Q^2\pmod U$, with the exchanged relation modulo $V$ from $PU$. Since $3\nmid Pd$, we have $z_P\equiv-e\pmod3$. Also, reducing the two equations for $24W$ modulo $P$ and adding gives
$$
 4e z_P Q^2\equiv1\pmod P.
$$

Write $z=z_A$, $z'=z_B$. As $A,B$ are coprime,
$$
 l=\frac{4e(zB^2+z'A^2)-1}{k}
   =4e(zr+z'/r)-1/k
$$
is an integer. Every unit modulo 24 has square 1, so
$$
 l\equiv e-4(z+z')\pmod{24}. \tag{3}
$$

For the other direction put
$$
 j_D=\frac{D^2-24(Ab_{AD}+Bb_{BD})}{k}
 \qquad(D=U,V).
$$
The numerator vanishes modulo $B$ by multiplying the $AD$ equation for $24W$ by $D^2$ and using $d^2\equiv1\pmod B$. The $BD$ equation gives divisibility by $A$. Therefore $j_D$ is integral and $j_D\equiv-e\pmod{24}$.

Add all four equations (2), multiply by 24 and substitute the definitions:
$$
 96W=128k^2+8d(zB^2+z'A^2)+2d^2-k(j_V U^2+j_U V^2).
$$
Using $d=8k+e$ and $24W=17kd+1$ simplifies this to
$$
 j_V U^2+j_U V^2=(2el-36)d+16e. \tag{4}
$$

## Bounding the integers

Equation (2) gives
$$
 -8P^2< z_P d < 6W/Q^2-8P^2<26.002P^2.
$$
Here $W/k^2<5.667$. We have $8A^2<d$ since $B>A$ and $d=8AB+e$. Hence $-1<z<3.251/r$, so $z=1$ for $e=-1$ and $z=2$ for $e=1$. Likewise $-1.001r<z'<3.251r$. Since $z$ is positive, $r<3.251$. This leaves $-3\le z'\le10$ and $|l|<60$ since $zr<3.251$.

The following complete Python check encloses $r$ in intervals of length $1/1000$. On each interval $[a,b]$, bound $4e(zr+z'/r)$ by allowing the two copies of $r$ to vary independently. The four endpoint choices bound that larger set.

```python
from fractions import Fraction as F

out = {}
for i in range(1000, 3251):
    a, b = F(i, 1000), F(i+1, 1000)
    for e, z in [(-1, 1), (1, 2)]:
        if z*a >= F(3251, 1000):
            continue
        for v in range(-3, 11):
            if (v+e) % 3 or not -F(1001, 1000)*b < v < F(3251, 1000)*b:
                continue
            endpoints = [4*e*(z*r+v/t) for r in (a, b) for t in (a, b)]
            for l in range(-60, 61):
                if (l-e+4*(z+v)) % 24:
                    continue
                if min(endpoints)-F(1, 10**8) <= l <= max(endpoints):
                    out.setdefault((e, z, v, l), []).append(i)
assert out == {(-1, 1, 1, -9): [1639, 1640]}
```

Thus $(e,z,z',l)=(-1,1,1,-9)$ and $1.639\le r\le1.641$. We finish without assuming an upper bound on $rw$ from (1).

## Two incompatible Pell equations

From (2), each term $24P b_{PD}$ is positive and less than $24W/E^2<2.15D^2$. Hence
$$
 -3.3 D^2/k < j_D < D^2/k.
$$
Now $V^2/k<8$ and $U^2/k<8w$ since $d=8k-1$. Thus $j_V\equiv1\pmod{24}$ leaves $j_V\in\{1,-23\}$. Equation (4) becomes
$$
 j_V w^2+18w+j_U=-16/V^2.
$$

If $j_V=-23$, then $j_U=23w^2-18w-16/V^2>4$. Comparing with $j_U<8w$ gives $w(23w-26)<16/V^2$, so $w<1.14$. This makes $4<j_U<10$, impossible modulo 24. Thus $j_V=1$, forcing $k<V^2$ and $w<8$.

Equation (4) reads $U^2+j_U V^2=-18d-16$. Since $d\equiv7\pmod{16}$, the two odd squares $U^2,V^2$ agree modulo 16. They are both 1 or both 9, so $j_U\equiv1\pmod{16}$. Together with $j_U\equiv1\pmod{24}$ and $-209<j_U<-19$, this leaves
$$
 j_U\in\{-47,-95,-143,-191\}.
$$
Completing the square gives
$$
 X^2-\frac{81-j_U}{16}V^2=-1,\qquad X=(U+9V)/4.
$$
Indeed $16\mid(U+9V)^2$ by the equation, so $X$ is an integer. The four candidate coefficients are $8,11,14,17$. The first fails modulo 4 and the next two fail modulo 11 and 7 respectively, since $-1$ is not a square modulo either prime. Hence $X^2-17V^2=-1$.

On the other hand $l=-9$ means $4(A^2+B^2)-9AB=-1$. Put $x=(B-A)/2>0$, $y=(B+A)/2$. Then
$$
 k=4(B-A)^2+1=16x^2+1,\qquad y^2-17x^2=1,\qquad
 128x^2+7=d=(4X-9V)V.
$$
Since $4<X/V<\sqrt{17}<33/8$, this gives $7<d/V^2<7.5$ and consequently $4<V/x<5$. Now
$$
 \eta=\frac{X+V\sqrt{17}}{y+x\sqrt{17}}
     =(X+V\sqrt{17})(y-x\sqrt{17})
$$
belongs to $\mathbb Z[\sqrt{17}]$ and has norm $-1$. We have $\eta>1$ since $X>4V>16x>y$ and $V>x$, and $\eta<V/x<5$ since $X/V<\sqrt{17}<y/x$. Its conjugate is $-1/\eta$, so its coefficient of $\sqrt{17}$ is the integer $(\eta+1/\eta)/(2\sqrt{17})$ strictly between 0 and 1. This is impossible.

Thus at least one of the four blocks must have nonconstant powers. The sufficient condition in the first section now gives $W/(A^2V^2)\ge\sqrt5$. The ratio bounds in the digest follow by (1) and $W/k^2<5.667$.
