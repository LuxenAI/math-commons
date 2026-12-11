# Collective divisibility and the two-prime column factor

<!-- digest -->
For any further [17-column product](saturation.md), group the full prime powers of $k$ by the **unordered** split $d=UV$, $U>V$, of their exceptional-column projections. The product in each group is at most $V^4$. If $d$ has just two prime divisors, then $k<3.3V^2$ and the larger prime power satisfies $U<26.4V+1$. In that case every character involving both primes of $d$ and exactly one prime of $k$ has only ordinary rows active. Two oppositely assigned primes of $k$ then force an exceptional column to reappear at a four-prime order. These restrictions need no parameter scan. They leave open whether $p=7$ is the only row count.
<!-- /digest -->

## A collective bound for each split

Use the [projection theorem](projection.md) with $k=|u|$, $e=\operatorname{sign}(u)$, $d=8k+e$, $p=kd$ and $L=34p+2$. Here $k\ge23$ is odd, $3\nmid kd$, $u\equiv-1\pmod{24}$, and $\gcd(k,d)=1$. We exclude the known solution $k=1$. Each full prime power $S$ in $k$ gives a split $d=UV$ into two coprime nontrivial factors. Arrange $U>V$, interchanging the two words separately for this calculation if necessary. On the nontrivial characters of $C_S$ the squared powers of the exceptional columns are constant, $3U^2x$ and $3V^2y$, with
$$
 3U^2x+3V^2y=L,\qquad x,y\in\mathbb Z_{>0},\qquad S\mid 3x-V^2.
$$

Fix $U,V$. Write $a=3x-V^2$. Then
$$
 -V^2<a<(L/d^2-1)V^2<3.3 V^2,\qquad
 U^2a\equiv L\pmod{V^2},\qquad a\equiv-1\pmod3.
$$
Indeed $L/d^2=17/4-17e/(4d)+2/d^2$ and $d\ge183$. Thus all possible $a$ lie in a single residue class modulo $3V^2$, with at most two choices and neither zero.

Write $K$ for the product of all $S$ using this split, regardless of orientation. If they all use one value then $K\mid a$ and $K<3.3V^2$. Otherwise the two values are $a,a+3V^2$. The prime powers in $K$ are pairwise coprime and odd, and exactly one of the two values is even. Hence
$$
 K\ \Big|\ \frac{a(a+3V^2)}2 .
$$
Writing $z=a/V^2\in(-1,0.3)$ gives $|z(z+3)|<2$ by monotonicity. Consequently $K<V^4$ in either case, since $V\ge5$.

For example, if $R$ is the largest full prime power in $d$ and $M=d/R$, the smaller member of every split is at most $M$. More precisely the member *omitting* $R$ is a product $W$ of full prime powers in $M$, and $V\le W$. Different splits give different $W$. Multiplying the bounds gives $k<M^{2\cdot 2^h}$ for $h$ distinct primes in $M$, as each enters exactly $2^{h-1}$ of the $2^h$ products. In particular a fixed $M$ permits only finitely many $R$.

### A common split forces both exceptional transforms on two-prime orders

Let $S,T$ be two different full prime powers of $k$ using the same unordered split. Compare the exceptional power attached to $U$ at the two projections, choosing the appropriate component at each. The possible numbers $3U^2x$ differ by zero or $\pm 3d^2$, by the preceding residue calculation. The same holds for the powers attached to $V$ by subtraction from $L$.

At $T$, both powers are congruent to $d^2$ modulo $T$ by the projection theorem. Hence at $S$ each is congruent to one of $d^2,-2d^2,4d^2$ modulo $T$. None vanishes modulo the base prime of $T$. Were either exceptional transform zero at an order involving positive powers of the primes of $S$ and $T$, reducing at the latter prime would annihilate its transform and thus its power at the corresponding pure $S$ order. This proves activity of both exceptional columns on the entire two-prime block, independently of orientation.

## Three-prime and four-prime orders

Now suppose $d=UV$ has exactly two distinct prime divisors, with $U>V$ the two full prime powers. Write $S$ for any full prime power of $k$. A block such as $SU$ denotes all orders with positive exponents on exactly those primes, allowing every exponent up to the indicated maximum. Call the ordinary transforms $A_1,A_2$ and the exceptional transforms $G_1,G_2$. At most one of $A_i,G_i$ is active for each $i$. At any nontrivial character the identity is
$$
 16(|A_1|^2+|A_2|^2)+|G_1|^2+|G_2|^2=L.
$$

We use the [neighbor and divisibility observations](composite.md#two-tools-for-neighboring-orders). Orders differing in the exponent of just one prime, with nontrivial order left after dropping that prime, must share an active transform. This includes two positive exponents, by reducing both to the common remaining order modulo a prime over the dropped prime. If a transform vanishes on every extension of a fixed order by a positive power of a new prime, its value at that order is divisible by the entire prime power. It is also divisible by $1-\omega$ at every nontrivial character by subtracting the constant word 1.

### Every $SUV$ block has both ordinary rows active

Each $S$ has opposite assignments on $SU$ and $SV$, because its split of $d$ is nontrivial. Thus the active sets there are $\{A_1,G_2\},\{A_2,G_1\}$ in some order. An $SUV$ character must meet both sets. It has either both ordinary transforms or both exceptional transforms, and the choice cannot vary with an exponent by the neighbor observation.

Suppose some $SUV$ has both exceptional transforms. Then every $UV$ order must have an exceptional transform by that neighbor, and an ordinary one by its neighbor $U$. It is mixed, with the same assignment at all levels. Let $A_i$ be absent throughout $UV$. Define $K_U$ as the product of all full prime powers $T$ of $k$ for which $A_i$ is absent at $TU$, and define $K_V$ similarly. Every $T$ makes opposite choices, so $K_UK_V=k$.

At a pure $U$ character the active $A_i$ is divisible by $(1-\omega)VK_U$. At a pure $V$ character it is divisible by $(1-\omega)UK_V$. The factors are coprime. At every conjugate the squared power is at most $L/16$, and the quotient by the indicated divisor is a nonzero algebraic integer. Taking its absolute norm therefore gives
$$
 3V^2 K_U^2\le L/16,\qquad 3U^2 K_V^2\le L/16.
$$
Multiplication and square roots yield $48p\le L=34p+2$, impossible. This proves the assertion for every $S$, with arbitrary prime exponents.

### Oppositely assigned $S,T$ force a mixed $STUV$ block

Choose $S,T$ giving opposite assignments on $SU,TU$. Such a pair exists. Otherwise one ordinary row is absent throughout all $SU$ and the other throughout all $SV$. The [pure-row projection bound](projection.md#infinite-exclusions) gives $U,V\le17$. The largest eligible distinct prime powers are then 13 and 11, whereas $d\ge183$.

Each of $STU$ and $STV$ must be either both ordinary or both exceptional by the complementary mixed neighbors. The preceding common-split argument gives both exceptional transforms on $ST$. Hence **both $STU$ and $STV$ are purely exceptional** by adjacency. Every $STUV$ order meets the exceptional block $STU$ as well as the ordinary block $SUV$. It is therefore mixed, with the same assignment at every level. In particular an exceptional column absent on every $SUV$ and $TUV$ order must return on $STUV$. This is a constraint on the higher interactions, not a classification when more primes divide $k$.

## A quadratic bound when $d$ has two prime divisors

Split $k=AB$ by the two opposite assignments above, taking $A<B$ and numbering the components so that $G_1,A_2$ are active on $SV$ for every full prime power $S$ of $A$. The opposite assignment holds on $TV$ for every full prime power $T$ of $B$. Both groups are nonempty. In this section $A,B$ without subscripts denote integer factors.

### Freezing the powers on $SV$

At each such character the triple results give
$$
 a_0=|A_2|^2/(3B^2),\qquad b_0=|G_1|^2/(48U^2),\qquad
 B^2a_0+U^2b_0=W:=L/48.
$$
Both normalized values are algebraic integers. Indeed every $STV$ is purely exceptional, giving divisibility of $A_2$ by $B$. Every $SUV$ is purely ordinary, giving divisibility of $G_1$ by $U$. The factor $1-\omega$ contributes the 3 in each squared power. Finally $16\mid |G_1|^2$ in the ring of integers by the energy equation, since $16\mid L$. The factors $16$ and $3U^2$ are coprime. Also $W$ is an ordinary integer by $24\mid17p+1$.

Since $B^2U^2>ABUV=p>W$, the solution is unique across all these characters, even as $S$ varies. In fact for any two solutions the difference of their first entries divided by $U^2$ is an algebraic integer by coprimality. At every embedding it has modulus less than $W/(B^2U^2)<1$. Its integral norm forces equality. Comparing with all Galois conjugates shows both entries are rational integers.

Moreover $V\mid a_0$ and $A\mid b_0$. For the first, fix a nontrivial $S$ character and vary the $V$ character. The power $|A_2|^2$ vanishes at the identity of $V$ and is constant $3B^2a_0$ everywhere else. Summing over the $V$ characters gives a multiple of $V$ among algebraic integers by orthogonality, so $V\mid(V-1)3B^2a_0$. Coprimality gives the claim. For the second, fix a nontrivial $V$ character and use $G_1=0$ at pure $V$, varying each $S$ in turn. This gives $S\mid b_0$ for every such $S$. Consequently, for positive integers $a,b$,
$$
 W=B^2Va+U^2Ab. \tag{1}
$$

### At least one more block has constant powers

Either $A\ge V/3$ or $A<V/3$. In both cases a second block satisfies the same strict interval test. We combine the resulting congruences using the coprimality of the factors.

**Case 1, $A\ge V/3$.** We have $A^2U^2\ge d^2/9>W$ since $L/d^2<4.3$. The entire argument therefore applies to $TV$ with the groups and word labels exchanged. In particular $W=A^2Va'+U^2Bc$ for positive integers $a',c$. Multiply (1) by $24V^2$ and reduce modulo $B$. Since $24W=17p+1$ and $(UV)^2\equiv1\pmod B$, this gives $B\mid V^2-24Ab$. Likewise $A\mid V^2-24Bc$, so
$$
 k=AB\ \Big|\ V^2-24(Ab+Bc).
$$
The integer on the right is odd, hence nonzero. Each subtracted term is positive and less than $24W/U^2<2.15V^2$, proving $k<3.3V^2$.

**Case 2, $A<V/3$.** Here $W<6k^2<B^2V^2$ by $d=8k+e$ and $k\ge23$. The same argument now applies to $SU$, exchanging $U,V$ and the word labels while retaining $A,B$. It gives $W=B^2Ua'+V^2Ab'$ for positive integers $a',b'$. Reducing (1) modulo $U$ yields
$$
 24B^2 Va\equiv1\equiv64 A^2 B^2\pmod U.
$$
The second congruence follows from $8AB=UV-e$. Thus $U\mid 3Va-8A^2$, and similarly $V\mid 3Ua'-8A^2$. Combining gives
$$
 d=UV\ \Big|\ 3(Va+Ua')-8A^2.
$$
This integer is nonzero modulo three. Both $Va$ and $Ua'$ are less than $W/B^2<6A^2$, so $d<28A^2$. In particular $k\le(d+1)/8<(28V^2/9+1)/8<V^2$.

**Conclusion.** In all cases $k<3.3V^2$ and $U=(8k+e)/V<26.4V+1$. Combining with the separate [finite bound](projection.md#finite-replay) $k>10^8$ yields $V>5504$.

There is one further sign restriction if $k\ge V^2$. Only Case 1 applies. The integer $j=(V^2-24(Ab+Bc))/k$ has $-3.3<j<1$ and $jk\equiv1\pmod{24}$. Since $k\equiv-e\pmod{24}$ we must have $j=-1$ and $e=1$. Add the two equations for $24W$ and reduce modulo $V$. This gives $2\equiv U^2(V^2+k)\pmod V$, or $U^2\equiv-16\pmod V$ since $8k\equiv-1\pmod V$. Hence the base prime of $V$ must be 1 modulo 4.

## A restriction for a smaller prime congruent to three modulo four

If the base prime of $V$ is $3$ modulo $4$, then **$U/V<26/9$**. Here is a refinement of both cases above.

In Case 1 let $j=(V^2-24(Ab+Bc))/k$ as before, now without the extra hypothesis $k\ge V^2$. Since $U,V$ are distinct odd numbers, $8k=UV-e>V^2$. Consequently $-26.4<j<8$ and $j\equiv-e\pmod{24}$. Adding the two expressions for $24W$ and reducing modulo $V$ gives
$$
 2\equiv -j k U^2\pmod V,\qquad jeU^2\equiv16\pmod V.
$$
For $e=1$ the only possibilities are $j=-1,-25$. For $e=-1$ they are $j=1,-23$. The first three combinations give a square congruent to $-16$ modulo $V$, impossible for the indicated base prime. The remaining combination gives $23k<3.3V^2$ and $UV=8k-1$, hence $U/V<26.4/23$.

In Case 2 put $z=(3(Va+Ua')-8A^2)/d$. The exact width gives $W/B^2<5.667 A^2$ by $k>10^8$. In fact
$$
 3(Va+Ua')-8A^2 < 6W/B^2-8A^2
 = 26 A^2+\frac{17e k+1}{4B^2}.
$$
It is simpler to retain the uniform upper bound $26.002 A^2$ at first. Since $d=UV>V^2>9A^2$, we get $-1<z<3$, and $z$ is nonzero. Reduction modulo 3 gives $zd\equiv1\pmod3$, so $z=1$ for $e=-1$ and $z=2$ for $e=1$. For the former sign the correction in the display is negative, so $d<26A^2$ and $U/V<26/9$. For the latter, $2d<26.002A^2$ already gives the desired strict bound. This proves the restriction.
