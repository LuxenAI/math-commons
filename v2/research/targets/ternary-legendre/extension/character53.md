# A finite character test for norm-one elements at 53

<!-- digest -->
For a phase in $K=\mathbb Q(\zeta_{53})$ with $r\bar r=1$, the exponents of its split prime ideals obey one linear equation modulo 4,889 if there are no other prime divisors. Each coefficient is certified by 53 small integers. The argument below requires neither a class-number computation nor a proof that the linear equation is sufficient. Applications include the [exact height minimum](sharp53.md) and testing a proposed Legendre mate.
<!-- /digest -->

## The test

Write $\zeta=\zeta_{53}$, $H=\{1,\ldots,26\}$ and $\sigma_t(\zeta)=\zeta^t$. For each prime $q\equiv1\pmod{53}$ choose a root $a_q$ of order 53 in $\mathbb F_q$. In the replay this is $b^{(q-1)/53}$ for the first $b\ge2$ giving a nonidentity value. Index the primes by
$$
 P_{q,j}=(q,\zeta-a_q^j),\qquad j\in(\mathbb Z/53)^*.
$$
Let $d_{q,j}=v_{P_{q,j}}(r)$, so $d_{q,-j}=-d_{q,j}$. Assume these primes contain the entire support of $(r)$ and that **no supported prime lies above** $\ell=15{,}028{,}787$.

Define $\chi(2^i\bmod53)=1972^i\bmod4889$. The [coefficient check](jacobi53.py) verifies that 2 generates the group, 1,972 has order 52, $\chi(-1)=-1$ and
$$
 \sum_{s\in H}\chi(s)=0.
$$
Then the necessary test is
$$
 \boxed{\sum_q c(q)\sum_{j\in H}d_{q,j}\chi(j)=0\pmod{4889}.} \tag{1}
$$
The direction of $\chi$ depends on the indexing convention. Both the choice of $a_q$ and the evaluation convention matter.

## A half-system generator from an integer vector

For each $q$ the input is a length-53 integer list $v$ with sum zero. Require all of the following.

* Its squared length is $2q$.
* Its periodic autocorrelation is $-q$ at exactly two opposite nonzero shifts $\pm s$ and zero at every other nonzero shift.
* $v(a_q^j)=0\pmod q$ for every $j\in H$, viewing $v$ as a polynomial in increasing order.

Set $J_q=v(\zeta)/(1-\zeta^s)$. This is integral, since $v(1)=0$ and $(1-\zeta^s)=(1-\zeta)$ as ideals. The correlation identity gives $J_q\bar J_q=q$. The denominator is a unit above $q$, so $J_q$ vanishes at each $P_{q,j}$ for $j\in H$. The conjugate identity and unramified splitting now force valuation exactly 1 there, 0 at every opposite prime and 0 away from $q$.

One source of such lists is the Jacobi sum with character $x\mapsto\zeta^{\log_{a_q}(x^{(q-1)/53})}$ away from zero. The small controls count the values on $x(1-x)$ for $2\le x<q$ and take a cyclic first difference. For large $q$ this loop would be expensive. Instead [short53.py](short53.py) starts from a lattice of polynomials divisible modulo $q$ by $\prod_{j\in H}(X-a_q^j)$, multiplies by $X-1$ and searches for short vectors. Only the three exact conditions above are used in the proof. A reduction failure leaves that prime uncertified.

## A functional on local units

Let $m=4889$, $z=1{,}394{,}016$ and $a=12{,}606{,}439$. Trial division and modular powering verify that $m,\ell$ are prime, $53m\mid\ell-1$ and $z,a$ have orders $53,m$ respectively in $\mathbb F_\ell^*$. For $x$ a unit at every prime over $\ell$ write $x_j$ for its reduction under $\zeta\mapsto z^j$. This reduction is in the local ring. If a particular numerator and denominator both vanish, cancel locally first.

Use the homomorphism from multiplication to addition
$$
 F(x)=\sum_{j=1}^{52}\chi(j)\log_a\left(x_j^{(\ell-1)/m}\right)\pmod m.
$$
It satisfies $F(\sigma_t x)=\chi(t)^{-1} F(x)$ by changing the index. It kills every $\pm\zeta^i$ because $m$ is coprime to 106. It also kills $1-\zeta^s$, since conjugating this element multiplies it by a root of unity and negates its functional value. Thus $c(q):=F(J_q)=F(v(\zeta))$. Any two certified generators differ by a unit with all conjugates of modulus one, hence by $\pm\zeta^i$ by the [integer-coefficient argument](prime.md#a-common-phase-for-the-three-digit-classes). The coefficient is therefore independent of lattice choices.

## Why the equation holds

The two elements
$$
 A=\prod_{t:\ t^{-1}\in H}\sigma_t(r),\qquad
 B=\prod_{q}\prod_{j=1}^{52}
     (\sigma_{j^{-1}}J_q)^{d_{q,j}}
$$
have identical valuations. Indeed $v_{P_{q,k}}(\sigma_t x)=v_{P_{q,kt}}(x)$. Both valuations at $P_{q,k}$ equal $\sum_{j:\ k/j\in H}d_{q,j}$. All valuations away from the primes over the supported rational primes vanish. Moreover all conjugates of $A,B$ have modulus one, using $\sum_j d_{q,j}=0$ for each $q$. Their quotient is therefore a unit of the preceding kind.

Now $F(A)=F(r)\sum_{s\in H}\chi(s)=0$. On the other side $F(B)=\sum_{q,j} d_{q,j}\chi(j)c(q)$. Opposite indices contribute equally. Dividing by two gives (1). The [controls](jacobi53.py) test the action of all 52 conjugations on two direct examples, with $c(107)=1748$ and $c(743)=2748$.
