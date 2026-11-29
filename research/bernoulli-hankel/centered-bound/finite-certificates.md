# Positivity for every degree through 1024

For every integer $0\le j\le1024$, the Bernoulli Hankel form $H_j(j+1)$ is positive definite. The [replay](pivots.py) certifies selected $H_d(m)$ by enclosing every pivot in a strictly positive real interval. One witness covers all $m-1\le j\le d$. Indeed $H_j(m)$ is a leading block of $H_d(m)$, and each integer shift from $m$ to $j+1$ adds a positive semidefinite rank-one matrix. The [receipt](pivots.txt) lists the witnesses in an unbroken chain. This extends [the exact staircase through 220](../threshold/README.md#1-exact-thresholds-for-d--220) for the target $m=j+1$. The minimum admissible $m$ above degree 220 and the conjecture in unbounded degree remain open here.

The same replay verifies the strict [sampling inequality (1)](README.md) at $m=d+1$ for $d=32,64,128,256,512,1024$. The standard-library [rational checker](check.py) also covers $d=12,16,20,24,28,32$. The interval endpoint $a$ changes with $d$, so the nesting argument for $H$ does not fill the gaps between these sampling tests. Shortening the sum in (1) to $j\le193$ at $d=200$ makes its first negative pivot occur at index 194, although $H_{200}(194)$ is positive definite. Thus the same sampling condition can fail at integers where the Bernoulli target holds.

## What the computation certifies

Let $Q$ denote the linear functional whose moments give the form. In the variable $z=2x-a$ the right integral on $[a/2,a]$ has moment $A_n=a^{n+1}/[2(n+1)]$ and the left integral on $[0,a/2]$ has moment $(-1)^n A_n$. Write $S_n=\sum_{j=(a+1)/2}^{m-1}(2j-a)^n$. The sampling functional has moments $(2(-1)^n-1)A_n+3S_n$. The Bernoulli functional has moments $(-1)^n A_n+S_n+(1-2^n)B_{n+1}/(n+1)$ by the midpoint identity. Both are exact rational inputs. At three small degrees, the checker separately expands the moments in the ordinary $x$ basis, transforms them back by the binomial theorem, and compares pivot signs with exact rational leading determinants for both forms.

For the monic orthogonal polynomials $p_k$ put $u_{k,j}=Q(p_k z^{k+j})$, $h_k=u_{k,0}$ and $r_k=u_{k,1}/h_k$. Orthogonality through degree $k-1$ implies $h_k=Q(p_k^2)$. Start with $p_0=1$, $r_{-1}=0$ and a zero previous row. The recurrence is

$$
p_{k+1}=(z-\alpha_k)p_k-\beta_kp_{k-1},\qquad
\alpha_k=r_k-r_{k-1},\quad \beta_k=h_k/h_{k-1}\quad(k\ge1),
$$

with $\alpha_0=r_0$ and the previous polynomial omitted at $k=0$. To see the formula for $\alpha_k$, the coefficient of $z^{k-1}$ in $p_k$ is $-r_{k-1}$ by telescoping. Hence $Q(zp_k^2)/h_k=r_k-r_{k-1}$. Orthogonality against $p_{k-1}$ forces $\beta_k=h_k/h_{k-1}$, and symmetry gives orthogonality to all lower degrees. Consequently

$$
u_{k+1,j}=u_{k,j+2}-\alpha_k u_{k,j+1}-\beta_k u_{k-1,j+2}.
$$

The positive pivots are squared norms in a triangular monic basis. Strict positivity through $k=d$ proves the whole matrix positive definite. A negative pivot after positive predecessors exhibits a polynomial of negative norm. The code constructs the moments with `fmpq` and evaluates the recurrence with Arb real balls. A pivot interval containing zero aborts the run. No numerical tolerance enters the sign test. [Python-FLINT real-ball arithmetic](https://python-flint.readthedocs.io/en/latest/arb.html)

Run `python -I -B pivots.py` with `python-flint==0.6.0` installed and compare standard output with [pivots.txt](pivots.txt).
