# A ramified-prime bound for the spectral quotient

<!-- digest -->
For a length-53 ternary word of composition $(17,18,18)$ with real periodic autocorrelation, the spectral norm divided by the common digit ideal norm is at least **86,947,452**. At length 59 and composition $(19,20,20)$ the lower bound is **715,738,290**. Each bound also holds with the norm of the phase denominator in place of the common ideal norm. The argument applies to a single word.
<!-- /digest -->

## The extra factor from two equally large digit classes

Use $p=53$ or $59$, $m=(p-1)/2$, $h=(p+1)/3$, and let $E,F,G$ be the sums of a primitive $p$th root $\zeta$ over the digit classes, in size order $(h-1,h,h)$. Put $K=\mathbb Q(\zeta)$ and $D=(E,F,G)$, of absolute ideal norm $M$. Each transform is nonzero and $E+F+G=0$. Real autocorrelation gives $F/E,G/E\in K^+$, the maximal real subfield. Write $Q=|E|^2+E\bar F+|F|^2$ for the spectral energy at the first frequency divided by three, $N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)$ and $L=N/M$. The integer $L$ is positive. [Common phase](prime.md#a-common-phase-for-the-three-digit-classes) · [Ideal valuations](order29.md#common-ideal-valuations)

The prime $\pi=1-\zeta$ has norm $p$. Since $E$ reduces to $h-1\ne0\bmod p$, it is a unit there. The two equal class sizes give $F-G\equiv0\bmod\pi$. The element $F-G$ is nonzero since its coefficient list is nonconstant, and $(F-G)/E$ belongs to $K^+$. The ramification index of $K/K^+$ at $p$ is two: $(1-\zeta)(1-\zeta^{-1})$ is a uniformizer in $K^+$ and has valuation two in $K$. Therefore $v_\pi(F-G)\ge2$. The product ideal $(\pi)^2D$ contains $F-G$ as these two ideals are coprime and both contain $F-G$. Hence
$$
 |\operatorname{Norm}_{K/\mathbb Q}(F-G)|\ge p^2 M .
$$
Both other differences of digit classes are nonzero members of $D$ and have absolute norm at least $M$.

## Bounding all conjugates

Let $A=EFG$, $B=E^2+EF+F^2$, $t=A^2/B^3$, and write $\mathcal G$ for the geometric mean over the $m$ real embeddings of the absolute value of each expression. At each embedding $E,F,G$ lie on a common real line in $\mathbb C$, so $|B|=Q$ and $t>0$. The polynomial identity
$$
 4B^3-27A^2=(E-F)^2(F-G)^2(G-E)^2
$$
gives $t<4/27$ after canceling their common complex phase. Taking the product over all real embeddings gives
$$
 \mathcal G(4-27t)^m =
 \frac{|\operatorname{Norm}_{K/\mathbb Q}((E-F)(F-G)(G-E))|}{N^3}
 \ \ge\ p^2L^{-3}.
$$

Also $\mathcal G(t)^m\ge L^{-3}$ since $A\in D^3$. For $k=7,8,9$ the element $B^3-kA^2$ lies in $D^6$ and reduces modulo $\pi$ to $h^6(27-4k)\ne0$. Taking its absolute norm gives $\mathcal G(1-kt)^m\ge L^{-3}$. These inequalities extend the auxiliary factors in the [original height bound](height.md#the-spectral-quotient).

Define
$$
 W(t)=t^{141}|1-7t|^{26}|1-8t|^5|1-9t|^5(4-27t),\qquad d=178.
$$
If $U$ is an upper bound for $W$ on $[0,4/27]$, multiplication of the five inequalities gives
$$
       L^{3d} U^m\ge p^2 .
$$
The exact check splits the interval into 50,000 equal closed subintervals. On each subinterval the absolute value of every linear factor is bounded by its larger absolute endpoint value. Multiplying those rational bounds and taking the maximum gives $U$. Using a common denominator throughout, the replay checks that the integer one below each bound violates the last inequality. The powers and interval count specify one certificate. [Integer replay](quotient.py)

| $p$ | Previous lower bound for $N/M$ | New lower bound for $N/M$ |
|---:|---:|---:|
| 53 | 79,220,757 | **86,947,452** |
| 59 | 646,016,307 | **715,738,290** |

If a proposed phase divisor has reduced denominator norm $R$, then $R\mid M$, so $N/R\ge N/M$. The new cutoff can be applied directly to that divisor. Run `python3 -IB quotient.py` from this directory to replay both bounds with the standard library.
