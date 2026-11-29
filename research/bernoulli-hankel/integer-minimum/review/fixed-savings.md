PASS

Reviewed `fixed-savings.md` at SHA-256 `8cb6f107026fb21fbc3ec1ccde126be05872592124d4ecbcda14a58c304e7765`, using sufficient condition (1) of `log-saving.md` at SHA-256 `a6d2aeabaf66c568d4adae3f9d26f80abe61c37d683049e3bbace449d212b8ca`.

**Cutoff.** Fix an integer $g\ge0$. Set $R=g+1$ and $A=(R+1)^2 1024^R$. For every integer $d\ge g+m_0$, the choice $m=d-g$ gives $R=d-(m-1)$ and $m^3>T^4$, including at $d=g+m_0$. The strict cube comparison is equivalent to $m^{3/4}>T$. Since $T=32KA>2K$, $T>1$ and $K\ge\max(J,R)$, we also have $m>T$ and every size hypothesis of (1). The least such $m_0$ is $1+\lfloor\sqrt[3]{T^4}\rfloor$, including when $T^4$ is a perfect cube.

**Comparison.** We have $0<\eta\le K/m<1/2$, so $\eta/(1-\eta)\le 2K/m$. With $L=1/8$, $2L=1/4$ and $(4/L)^{2R}=1024^R$. The harmonic bound $H\le1+\log(2m)$ gives $e^{-H/4}\ge(2em)^{-1/4}>1/(2m^{1/4})$ since $2e<16$. Thus the right side of (1) exceeds $1/(16A m^{1/4})$. The strict inequality $2K/m<1/(16A m^{1/4})$ is exactly $m^{3/4}>32KA$. This proves positivity for the full stated tail.

**Underlying criterion.** In (1), the last positive grid mode has relative squared contribution at least $X^2 L e^{-2LH}/A$ by the product weight on $[0,L]$ and the shifted Legendre bound. Each higher mode contributes in absolute value at most $X^2[256J^2R/(6m)]^j$ by its projection bound and the signed norm ratio. Summing the geometric series gives the required strict inequality. Lower modes have positive norms. The exceptional zero high-degree projection leaves only these positive modes. I checked the constants in those inequalities and reran `projection_check.py`, whose three projection tests agreed at 36 fractional grids.

**Last exception.** The failure set lies in the finite range $0\le d<g+m_0$. It contains $d=0$ for every allowed $g$, since $m_*(0)=1>-g$. Positivity at the signed integer $d-g$ is equivalent to $m_*(d)\le d-g$, by the positive rank-one update and failure at all nonpositive parameters. One plus the largest failure is therefore both sufficient and minimal as a permanent starting degree.

**Independent check.** Exact integer cube comparisons and rational fourth-power comparisons verified the cutoff and the strict sufficient inequality at $m=m_0$ for $g=0,1,2,4,10,25,50,150$. No defect found. The computable bound guarantees termination of the finite exception search. It need not be its sharp cutoff and gives no limiting fraction.
