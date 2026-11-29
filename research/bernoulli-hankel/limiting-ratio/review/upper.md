pass

## Target match

Reviewed `research/bernoulli-hankel/limiting-ratio/upper.md`, SHA-256 `eafe0fe006bfbc0e4aa5320ff77c32ed598e3ff5686f3f70dce7cce12dd60be1`. The conclusion is the requested upper limit for the first positive integer at which the matrix of degrees 0 through d is positive definite, with the stated Bernoulli convention and the unique root of c atanh(c) = 1 in (0,1).

## Claims checked

1. A failing quadratic form supplies a nonzero p even in the singular case. For a monomial of degree k an antidifference is B_{k+1}(x)/(k+1), which has mean zero on [0,1]. Hence every primitive Q satisfies L_m(ΔQ) = Q(m) − ∫Q. With Q(m) = 0, the mean is nonnegative. A nonconstant polynomial with this property is strictly positive at some interior t. Shifts give Q(j+t)>0 through j=m and Q(j)≤0 through j=m. On each of m disjoint open intervals the integer with nonpositive value either forces two sign crossings or is itself a zero. In the latter case an odd-multiplicity zero forces another crossing, whereas an even-multiplicity zero already counts twice. This includes the interval ending at m+t. Thus 2m≤deg Q≤2d+1 and every d has a positive-definite integer by d+1.
2. On the initial cell the Chebyshev coefficient bound and the chain factor 2 yield the stated derivative estimate. At a negative peak, a one-sided interval of length 1/[8(n+1)^3] fits and stays below half the peak depth. Its deficit must be covered by positive area, even when ∫Q=0. Positive peaks increase and negative depths decrease across cells, proving (1) with C=16.
3. On the one-point compactification the limit keeps all n/(2m) mass, including escape to infinity. Each forced pair lies within 2/m of its associated grid point j/m. Uniform continuity on a compact neighborhood of [0,1] gives domination of Lebesgue measure by testing arbitrary nonnegative continuous functions. The logarithmic kernel tends uniformly to zero at infinity. For |z|≤R the Lebesgue measure where K<−u is at most 2√(1+R²)e^(−u), so the integrated truncation error is uniformly O_R(e^(−T)). For large |z| no tail occurs. Compactness and uniform continuity of the truncated kernels give both uniform convergence of their potentials and the upper bound along moving maximizers. Integration over an interval left of y followed by shrinking it proves the Lebesgue-point comparison. The cell penalty vanishes since μ>0. This gives a locally integrable nondecreasing representative, hence a positive distributional derivative.
4. With x=a+(b−a)sin²θ and u=tan θ, the reciprocal arcsine integral for real z>b is 2∫₀^∞ du/[(z−a)+(z−b)u²]. Analytic continuation gives π/√((z−a)(z−b)) with the prescribed branch. Splitting x−a then gives (2) with the displayed minus sign. The quotient (z−a)/(z−b) has negative imaginary part in the upper half-plane, so the continued square root has positive real part there.
5. For 0<ε≤1 the lifted normalized kernels are bounded above uniformly and lie above K. The integrable negative part just estimated gives L¹ convergence on the product with the finite measure, hence for the potentials. At fixed ε the derivative integrand is bounded by 1/ε and the mollified weight is a nonnegative smooth interior test. Fubini therefore applies. The atom at infinity contributes neither derivative nor constant term in the transform. Retaining only Lebesgue measure at t>b+v in the nonnegative subtracted term gives an upper bound. Fatou gives a lower bound on that term's limit inferior, in the required direction. The moving endpoint t=b+v has zero Lebesgue mass, and its inverse-square-root singularity is integrable. Atoms anywhere and roots in either half-plane need no boundary evaluation.
6. Substituting u=t−b−v gives the integral of √(1+(b−a)/u) until 1−b−v. Its continuity as v→0, then as a→0, follows by domination by 1+√(b/u) on a fixed bounded u interval. The substitution t=b cosh²θ gives √(1−b)+b asinh√((1−b)/b). For b=1−c² this is c+(1−c²)atanh(c)=1/c. Uniqueness follows from strict increase of c atanh(c) from zero to infinity. Every positive cluster point of (m_*−1)/d is thus ≤c, and boundedness and the vanishing 1/d finish the statement.

## Defects

None.

## Independent checks

`python3 -I -B upper_check.py` passed. Expanding the squared transform at infinity independently matches 84 exact rational coefficients against beta-integral moments. Seven upper-half-plane numerical quadratures check the branch, including both endpoints approached from above. Positive-series rational enclosures give 0.8335565596009646 < c < 0.8335565596009648. A separate quadrature gives the dual integral at this parameter within 5e−10 of 1/c.

## Status boundary

This review establishes the upper-limit argument at the specified hash. The lower bound, priority, formal verification and independent GitHub-owner acceptance are outside its scope.
