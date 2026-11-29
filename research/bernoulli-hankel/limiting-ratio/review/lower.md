pass

## Target match

I reviewed `ratio-pade-critical.md`, SHA-256 `96cc15e214534279446c7942b38b8cf303edcb0dcfe13bf2bfdd11e08a246e40`. The target was the one-sided assertion liminf m_*(d)/d ≥ c, where H_d(m) has entries B_{i+j+1}(m)/(i+j+1) for 0 ≤ i,j ≤ d, m_*(d) is the first positive integer with H_d(m) positive definite, and c atanh(c) = 1. The manuscript proves all these quantifiers. Its definition using integer m gives the same threshold, as H_d(m)_{00}=m−1/2 excludes nonpositive integers. The function c atanh(c) increases continuously from zero to infinity on (0,1), so the specified root is unique.

## Claims checked

1. Lines 8–10. The Bernoulli generating function gives the exponential series for L_m by subtracting the principal part 1/z. Multiplication by exp(z)−1 gives exp(mz)−(exp(z)−1)/z, proving the primitive identity coefficient by coefficient. The polynomial ΔQ has even degree 2D and positive leading coefficient. Real roots of a nonnegative real polynomial have even multiplicity. Choosing half of each such multiplicity and one member of each conjugate pair produces a complex polynomial U of degree D with ΔQ=U times its conjugate. Taking its real and imaginary parts proves that a negative value of L_m(ΔQ) forces a negative quadratic form on real polynomials of degree at most D.

2. Lines 14–22. For A=1−c², w=√(1−A/z) is in the first quadrant for Im z>0. The imaginary part of (w+c)/(w−c) is −2c Im(w)/|w−c|². This verifies the claimed logarithm branch, including imaginary part −π along (A,1). Along (0,A) its argument equals −2 arctan(c/v) at w=iv. Thus the upper imaginary jump gives unit density plus the displayed positive σ on (0,A), and unit density on (A,1). The coefficient of 1/z at infinity is (−A/2)(−2h−2c/A)=Ah+c=h, and the constant vanishes because atanh(c)=h. Small endpoint circle contributions vanish at 0 and 1, respectively by bounds of order radius to the power 1/2 and radius times its logarithm in absolute value. The bounded branch point at A also introduces no point mass. Schwarz reflection and Cauchy integration give precisely the transform claimed. Its real boundary values are 0 on (0,A] and 2(atanh(w/c)−w/c) on (A,1), which is positive there. Subtracting the uniform-density transform proves (1).

3. Lines 26–28. The uniform smoothing requires care at zero. For 0<t,ε≤t0 and t0 sufficiently small, the real part of the logarithm involving w is bounded, |w| is at most a constant times t^(−1/2), and the logarithmic uniform-density term is bounded in magnitude by a constant plus |log t|. The term δ/t dominates all these losses and g(t) simultaneously after shrinking t0. The second δ/t supplies the required positive slack δ. On [t0,t1] continuity on the closed upper side of the cut, including w→0 at A, yields uniform convergence to the boundary value. On [t1,1) take t1>max(A,1/2). Every kernel in Re F(t+iε) is positive and g≤0, giving (2) there as well. The height ε is fixed before the degree tends to infinity.

4. Lines 32–39. Positive density on (0,A) gives weak convergence of midpoint quantiles with their indicated masses to σ. Uniform continuity of the smoothed kernel on the compact product upgrades this to uniform convergence in t, by a finite net of t values. The logarithmic derivative of each quadratic factor contributes 2 Re[(t+iε−s_j)^(−1)]/N. Since k≥2δN, (2) and the uniform approximation give the bound on line 36. On (0,m), x+1<N and integration of this inequality bounds the log ratio below by g((x+1)/N) since g is decreasing. The endpoint simplifies exactly to log((m−x)/(x+1)) using N=m+1.

5. Lines 41–43. Moving the two uncancelled grid factors to the same side and squaring yields precisely the displayed bracket. Multiplication by the common grid squares gives ΔQ identically, also at roots by polynomial identity. When x≥m>NA each off-axis factor increases and x+1 exceeds both x and |x−m|. For x≤−1, each off-axis factor decreases, |x|≥|x+1|, and |x−m|≥|x+1|. These inequalities give the nonnegative bracket with the odd powers there. On (−1,0) the values Q(x) and Q(x+1) have opposite signs in the required order. Continuity covers the junctions. Q vanishes at m and is positive on (0,1) for positive m. This proves strict negativity of the primitive functional although ΔQ is globally nonnegative.

6. Line 45. Half the degree of ΔQ is m+1+k+2l, so D/N→1+2δ+h−1=h+2δ. At each fixed 0<μ<c use δ with μ(h+2δ)<1, then m=floor(μd) gives D≤d eventually. Embedding the negative direction at degree D by zero-padding gives a negative direction at degree d. Bernoulli differencing gives H_d(j+1)−H_d(j)=(j^i)_i(j^i)_i^T, so positivity at any smaller positive integer would imply positivity at m. This proves the claimed lower bound by letting μ approach c.

## Defects

None identified.

## Independent checks

- I rederived the density and the real part of the transform independently before opening the pinned manuscript. Its mass can also be checked without a contour. Under t=A/(1+v²), integrating v over t gives Aπ/2. Integrating arctan(v/c) by parts gives Ac times the integral of 1/[(v²+c²)(v²+1)] on (0,∞), which is Aπ/[2(1+c)]. Hence the extra mass is A/c−A/(1+c)=1/c−1 as required.
- Exact Python rational arithmetic using the binomial Bernoulli recurrence verified L_m(Δx^k)=m^k−1/(k+1) for all k=0,…,30 and m=0,…,12, a total of 403 identities. The exact cancelled-grid ratio was also verified for all m=1,…,14 and noninteger x=p/7, −20≤p<200.
- As a numerical diagnostic, independent 16,000-panel midpoint quadrature with t=A sin²θ agreed with the closed transform of σ within 5×10^(−8) at z=2, −1+0.2i, 0.005+0.001i, 0.21+0.03i, 0.4+0.003i and 0.99+0.01i. Bisection gave c=0.8335565596009646. The proof of the transform and the limit is analytic. The manuscript cites no external verifier.

## Status boundary

This hash-bound mathematical review establishes the stated lower-bound argument. It supplies no upper bound, next-order asymptotic, priority finding or independently owned GitHub ledger acceptance.
