# The smallest integer parameter in the Bernoulli Hankel problem

Given a degree $d\ge0$, how small can an integer $m$ be while the Hankel matrix with entries $B_{i+j+1}(m)/(i+j+1)$, $0\le i,j\le d$, is positive definite? Write the first such integer as $m_*(d)$. It exists by the [all-degree theorem](../shifted-sums/README.md), and every larger integer also works.

**Exact evaluation.** A single rational matrix built from $d$ gives $m_*(d)$ in every degree. In practice, eliminate its rows and columns starting at the bottom right. The first negative pivot gives the threshold directly. Two degree-only formulas give the same answer using a characteristic polynomial or one scaled eigenvalue. They encode the threshold signs algebraically. They do not establish a simple scalar law for the staircase. [Definitions and proof](formula.md) · [Why no pivot can vanish at an integer](nonsingularity.md)

**The first saving has a sharp starting degree.** The choice $m=d-1$ works exactly when $d\ge8$. All seven smaller positive degrees and degree zero fail at that endpoint. The proof reduces infinitely many degrees to two exact $3\times3$ matrices, and a separate interval replay covers the small degrees. [Sharp transition and proof](one-less.md) · [Direct small-degree replay](one_less_small.py)

**How far below the degree?** The difference $d-m_*(d)$ tends to infinity. For example, $m_*(d)\le d-\lfloor(\log d)/16\rfloor$ for every sufficiently large $d$, with natural logarithms. In the other direction, $\liminf m_*(d)/d\ge1/(2\theta_0)=0.676512\ldots$, where $\theta_0=\cos\theta_0$ in $(0,\pi/2)$. The first proof controls the signed higher-degree terms of a shifted grid, while the second constructs polynomials with a strictly negative quadratic form. [Upper bound](log-saving.md) · [Lower bound](lower-bound.md) · [Explicit cutoff for any fixed integer saving](fixed-savings.md)

| Degree $d$ | Smallest integer $m_*(d)$ | Last failing integer |
|---:|---:|---:|
| 256 | 213 | 212 |
| 512 | 426 | 425 |
| 1,024 | 853 | 852 |

At each smaller neighbor the first $d$ pivots are positive and the final pivot is strictly negative. At the stated minimum all $d+1$ pivots are positive. The computation uses exact rational moments and outward-rounded interval arithmetic, aborting if any interval contains zero. The rank-one positive update then rules out every earlier integer. [Certificate output](sample_thresholds.txt) · [Earlier complete table through degree 220](../threshold/staircase_220.txt)

**What is open.** Does $m_*(d)/d$ have a limit? The existing model predicts the solution of $c\operatorname{artanh}(c)=1$, about $0.83355656$. The evidence above neither proves existence nor identifies the constant. Even if the prediction holds, no fixed affine rounding rule $\lfloor\alpha d+\beta\rfloor$ or $\lceil\alpha d+\beta\rceil$ reproduces all the integer answers. [Model](../threshold/README.md#5-a-heuristic-for-the-threshold-constant) · [Four exact counterexample values](formula.md#practical-exact-evaluation)

## Replay

From this directory, run the following with ordinary Python 3. The polynomial option is intended for small degrees.

```sh
python3 -I -B minimum.py 35
python3 -I -B minimum.py --polynomial 4
python3 -I -B test_minimum.py
python3 -I -B nonsingularity_check.py
python3 -I -B projection_check.py
python3 -I -B one_less_check.py
python3 -I -B symmetric_check.py
```

For the three larger degrees, use Python with `python-flint==0.6.0` installed.

```sh
python3 -I -B sample_thresholds.py ../centered-bound/pivots.py
python3 -I -B one_less_small.py ../centered-bound/pivots.py
```

The [local mathematical reviews](review/) identify their manuscripts by SHA-256. Independent acceptance on the shared ledger requires a reviewer from another GitHub owner.
