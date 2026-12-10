# A linear prime-power bound for two primes in the row factor

<!-- digest -->
Suppose a further [17-column product](seventeen.md) has $k=ST$ with $S<T$ the full powers of two distinct primes. Then **every full prime power $R$ in $d=8k+e$ satisfies $R<17S$**. This replaces the [quadratic bound](cofactor.md#why-a-fixed-cofactor-leaves-a-finite-problem) in this case. The main point is that a change of assignment between $S$ and $T$ forces both exceptional transforms to be active on the entire three-prime block. The proof works for unbounded $S,T$ and arbitrary exponents.
<!-- /digest -->

Use $p=kd$, $L=2(17p+1)$ and $e=\pm1$. The [projection theorem](projection.md) gives $k>10^8$, $k\equiv-e\pmod{24}$, and $2,3,17\nmid p$. At each nontrivial order write $X_i,Y_i$ for the squared magnitudes of the ordinary and exceptional transforms, respectively. We use
$$
 X_iY_i=0,\qquad 16(X_1+X_2)+Y_1+Y_2=L.
$$
A block such as $SR$ includes every character order formed with **positive** powers of those two primes, up to their exponents in $p$. Activity at one order holds for all characters of that order by conjugacy.

## Unchanged assignments and a common divisor

On $SR$ and $TR$ the active transforms are one ordinary row and the opposite exceptional column, with the assignment constant throughout each block by [the prime-power argument](projection.md#one-choice-for-every-mixed-block). Call $R$ unchanged if these two assignments coincide. Then one ordinary transform vanishes on both blocks, so its projection at $R$ has divisor $k$. The [projection bound](projection.md#infinite-exclusions) gives $R\le17$. Consequently the product $H$ of all unchanged $R$ divides $5\cdot7\cdot11\cdot13=5005$. Set $D=d/H$.

The nonprincipal exceptional powers are constant on each entire prime-power projection $S$ and $T$. Denote them $Y_i(S),Y_i(T)$. For each $i$ we have
$$
 Y_i(S)\equiv d^2\pmod S,\qquad Y_i(T)\equiv d^2\pmod T,
 \qquad Y_1(S)+Y_2(S)=Y_1(T)+Y_2(T)=L
$$
by [the projection congruences](projection.md#consequences). They are ordinary integers divisible by 3.

For either numbering of the words there is an integer $n$ with
$$
 Y_1(S)-Y_2(T)=Y_1(S)+Y_1(T)-L=3nD^2. \tag{1}
$$
Indeed, for every $R\mid D$ that is a full prime power, the absent exceptional transforms on $SR$ and $TR$ have opposite indices. Thus either $Y_1(S),Y_2(T)$ are both divisible by $R^2$, or $Y_2(S),Y_1(T)$ are both divisible by $R^2$. The two differences have opposite signs. Combine the divisibilities over the coprime full powers, using $3\nmid D$.

## An ordinary three-prime block is impossible when the assignments change

Take a full power $R\mid D$. Each order in $STR$ must meet the two complementary active sets of its neighbors $SR,TR$ by [the neighboring-order observation](composite.md#two-tools-for-neighboring-orders). Thus either both ordinary transforms or both exceptional transforms are active. The choice is uniform throughout the block. Indeed two positive exponents of a given prime with the remaining order fixed cannot give disjoint active sets: reducing at that prime would force every transform at the remaining nontrivial order to vanish there, contradicting $L\equiv2$ modulo that prime.

If both ordinary transforms were active throughout $STR$, every order in $ST$ would need an active ordinary transform by that neighbor, and an active exceptional one by its neighbor $S$. The mixed assignment is the same for all exponents by the same reduction. Number the words so that the first exceptional transform vanishes on $ST$. The [divisibility observation](composite.md#two-tools-for-neighboring-orders) then gives
$$
 T^2\mid Y_1(S),\qquad S^2\mid Y_1(T).
$$
Apply (1) modulo each of $S,T$. Since $L\equiv2$ and $d^2\equiv1$ modulo $k$, it follows that
$$
 3nD^2\equiv-1\pmod k,\qquad k\mid H^2+3n.
$$
The latter integer is nonzero as it is 1 modulo 3. Both powers in the difference in (1) are strictly between zero and $L$. Since $L/d^2<4.3$,
$$
 -3.3H^2<H^2+3n<5.3H^2.
$$
We have $3.3\cdot5005^2<10^8$ and $5.3\cdot5005^2<2\cdot10^8$. Every proper divisor of 5005 is at most 1001. Thus $H=5005$, $k=H^2+3n$ and $k\equiv1\pmod3$, forcing $e=-1$.

This exceptional alternative can be checked without factoring $k$ or $D$. For each $r=5,7,11,13$ an unchanged assignment means either $Y_1(S),Y_1(T)$ both vanish modulo $r^2$, or their two complements do. By (1) and $k=H^2+3n$ this requires
$$
 kD^2\equiv L\ \text{or}\ -L\pmod{r^2}.
$$
Since $D=(8k-1)/H<43H$, the following is a complete integer check of the remaining short interval. It tests 273 possibilities and retains none.

```python
H = 5005
count = 0
survivors = []
for D in range(1, 43*H):
    k, rem = divmod(H*D+1, 8)
    if rem or k <= 10**8 or k % 24 != 1 or 10*k >= 53*H**2:
        continue
    count += 1
    L = 34*k*H*D+2
    if all((k*D**2-L) % r**2 == 0 or (k*D**2+L) % r**2 == 0
           for r in (5, 7, 11, 13)):
        survivors.append((D, k))
assert (count, survivors) == (273, [])
```

We conclude that **both exceptional transforms are active on every $STR$ with $R\mid D$**.

## The linear bound

Choose the ordinary row active at $SR$. Its transform vanishes on $TR$ by the change of assignment, and on $STR$ by the result just proved. Thus its transform at every nontrivial order in $R$ or $SR$ is divisible by $T$. At pure $S$ the transform is zero, and the principal value $2ek$ is divisible by $T$ as well.

Fold this row to $SR$ positions by summing over the other coordinates. Every coefficient is divisible by $T$ in the Eisenstein integers, by Fourier inversion and $\gcd(SR,T)=1$. Each is nonzero since it sums $p/(SR)$ cube roots and $3\nmid p$. Divide by $T$. The new sum has modulus $2S$. At most $S(R-1)$ nonprincipal characters can contribute, because all nonidentity characters of $S$ have zero transform. Every divided squared magnitude is at most $L/(16T^2)$. Parseval gives
$$
 (SR)^2\le4S^2+S(R-1)\frac{L}{16T^2},
 \qquad
 R^2\le4+(R-1)\left(17S+\frac{17e}{8T}+\frac1{8ST^2}\right).
$$
The last two terms in parentheses sum to less than $1/2$ since $T>S\ge5$ and $T\ge7$. For $R\ge17S$ the right side is at most $4+(R-1)(R+1/2)<R^2$, a contradiction. Unchanged powers already satisfy $R\le17<17S$. This proves the bound for all full prime powers of $d$.

## A constant fold and a sparse partner

Write $s,t$ for the base primes of $S,T$ and retain one fixed numbering in (1). Suppose at any order in $ST$ the first exceptional transform vanishes. Reduce at a prime ideal over $t$ to see that $Y_1(S)\equiv0\pmod t$ at the remaining pure order, and similarly $Y_1(T)\equiv0\pmod s$. Constancy on the full prime-power projections is essential here. Reducing (1) as before, but now only at the base primes, gives
$$
 st\mid H^2+3n.
$$
Absence of the other exceptional transform at any order in $ST$ would similarly give $st\mid H^2-3n$. These divisibilities cannot hold together, since $st$ is coprime to $2H$. Hence at least one exceptional transform is active at **all** orders in $ST$, and both are active throughout if $st\ge5.3H^2$. Both are also active if $k$ is square-free, since then $st=k$ and the argument of (1) through the 273-case check applies to either numbering.

Consequently at least one ordinary row, folded to $k$ positions, is the constant $2e$. Indeed all its nonprincipal transforms vanish on $S,T,ST$ and its sum is $2ek$. The other fold $f$ admits an explicit restriction even if it is nonconstant. All its transforms on $ST$ are divisible by $D$ because all extensions $STR$ for $R\mid D$ have both ordinary transforms zero. This holds also for the nonprincipal transforms at $S,T$, which vanish. Subtract the constant $2e$ from $f$ to remove the principal frequency. Fourier inversion and $\gcd(k,D)=1$ show every difference is divisible by $D$ in the Eisenstein integers. It is also divisible by $1-\omega$ since $f$ sums $d$ symbols at each position and $d\equiv2e\pmod3$.

Thus $f=2e+D(1-\omega)z$ with an integral Eisenstein array $z$ on $C_S\times C_T$ of zero row and column sums. Parseval and the spectral bound give
$$
 \#\{x:z(x)\ne0\}
 \le\sum_x |z(x)|^2
 \le \frac{(S-1)(T-1)}{ST}\frac{L}{48D^2}
 <\frac{4.3H^2}{48}.
$$
In particular $H=1$ or $5$ forces both folds constant, since any nonzero array of zero row and column sums needs at least four nonzero positions. The bound on the support is independent of the size of the two row factors. These constraints do not yet exclude all $k$ with two distinct prime divisors.
