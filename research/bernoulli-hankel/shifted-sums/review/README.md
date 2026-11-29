pass

## Target match

For the stated Bernoulli convention and a matrix of size $d+1$, the first note proves strict positive definiteness for all real $m\ge d+1$ and integers $d\ge0$. This includes the assigned endpoint and Coulombel’s $m=2d+1$. The second note proves the claimed classification at $m=d$ and the real half-line $m\ge d$ for $d\ge3$. Peter Taylor’s December 2025 comment explicitly suggested the first endpoint following calculations through degree 19. [Original question and discussion](https://mathoverflow.net/questions/504555/is-this-hankel-matrix-involving-bernoulli-polynomials-positive-definite)

Reviewed SHA-256 digests under `research/bernoulli-hankel/shifted-sums/`

| Artifact | SHA-256 |
| --- | --- |
| `README.md` | `8cbb919a5699868efbd04c058adbea58087d14dfa8ed84606d771b8de006b2e6` |
| `diagonal.md` | `385a14d9a9b3c83b554a04c4afc0b4843afc486f9ddbd228526c6532083cb1c8` |
| `check.py` | `44c1c15302d1fac7f09cdadb356a80d155278b242e8cde86a7014081bb4f905e` |
| `diagonal_check.py` | `858aab859fb7c03e7db8c2e4d055b015600bab5f1ab96b4e99aa17e57ddca6fa` |

## Claims checked

1. For a fixed shift, telescoping on every positive integer grid gives a polynomial identity in its length. Substituting $N=m-u$ leaves the desired Bernoulli value minus $B_{n+1}(u)/(n+1)$, whose integral vanishes because $n+2\ge2$. This also checks the constant monomial. [DLMF §24.4](https://dlmf.nist.gov/24.4)
2. Rank at each signed integer $j$ with $|j|<r$ is at most $|j|$, using a negative sum over $j,\ldots,-1$ for $j<0$. Independent constant left nullvectors supply $r-|j|$ row factors. Their total multiplicity equals the degree $r^2$, with positive Hilbert leading coefficient. Thus every leading minor through size $d+1$ is positive for $N>d$. The shift-averaged square is strictly positive on $0\le u<1$ even at $m=d+1$. Helfgott–Gessel give the same determinant on the grid $1,\ldots,N$, related by unitriangular translation. [Helfgott–Gessel, Lemma 11](https://emis.de/ft/30711)
3. At $N=d-u$, $0<u<1$, the lower block through degree $d-1$ is positive definite. Its invertibility suffices to construct the monic orthogonal polynomial of degree $d$. The determinant ratios and the Cauchy determinant give $h_d/h_{d-1}=d^2(N^2-d^2)/(4(4d^2-1))$. Reversing the grid gives the subleading monic coefficient $-d(N-1)/2$. Consequently the translated polynomial with leading coefficient $c$ has penultimate coordinate $dc(u-v)/2$ with a fixed $v$. After dividing by $d^2c^2h_{d-1}(d)/4>0$, the two highest contributions are bounded below by $V_d-\int_0^1 u(2d-u)w_d(u)\,du/(4d^2-1)$. All omitted squares have positive coefficients. Degrees below $d$ are directly positive.
4. The two new factors in $w_{d+1}/w_d$ have product at least $(2d-1)/(2d+1)$ and at most 1. Taking the minimum over all shifts preserves the lower bound for $V_{d+1}$, and $M_{d+1}\le M_d$. Thus $(2d-1)V_d/M_d$ is nondecreasing. At $d=4$, $V_4/M_4=6078022543/37483093410>1/7$. Since $1/(2d-1)>2d/(4d^2-1)$, the claimed strict bound propagates. At $d=3$, the normalized margin is $13331/11055625>0$. At $d=0,1,2$, the full determinants are respectively $-1/2,-1/144,-1/9600$.
5. Substitution of $-z$ in the exponential moment series followed by multiplication by $e^{mz}$ gives $e^{mz}/z-e^z/(e^z-1)$, with canceling poles. The reflected matrix therefore has the integral of the monomial outer product minus $H_d(1)$. Its increment from $d$ to $m\ge d$ is positive semidefinite. Each basis change is invertible, which transfers strict positivity back to $H_d(m)$.

## Defects

None found in the assigned claims.

## Independent checks

Both supplied checkers passed with `python3 -I -B`. The first checks the determinant through size six at 12 parameters and the averaging identity through degree 11 at seven parameters. The second checks the three exceptions, the two rational bases and leading minors for degrees 3 through 8.

The separate script `bern-shift-cold-check.py` (SHA-256 `f70fbfc44e906ff24de2625005f448da076f2162392f7b9cbd8caa1e220935e9`) passed under the same command. Falling-factorial summation and exact Gram–Schmidt check the signed norms and subleading coefficient at 32 fractional grids through degree eight. Beta integrals independently check both rational bases and the positive margin through degree 30. Formal series division checks the reflected formula and required signs at 30 parameters.

## Status boundary

Same-owner mathematical review of these exact files. Different-owner ledger acceptance, literature priority, sharp thresholds below the proved half-lines and formal proof verification remain outside this verdict.
