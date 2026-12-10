# Three weight-two inputs at budget six

There is no Boolean gate $f$ on three heavy and ten ordinary bits of weights 2 and 1, respectively, with weighted degree at most six, $f(0)=0$ and $f(e_i)=1$ for all 13 bits. The following integer certificate applies without any symmetry assumption on the gate.

## Divisibility and energy

Write $F=32(1-2f)=\sum_S c_S\chi_S$ with $\chi_S(x)=(-1)^{\sum_{s\in S}x_s}$. If $S$ uses $i$ heavy and $j$ ordinary bits, $c_S=0$ for $2i+j>6$. Otherwise $c_S=2^i z_S$ for an integer $z_S$. Indeed, the multilinear polynomial of $f$ has integral coefficients by Boolean Möbius inversion. Each monomial contributing to $c_S$ contains $S$, hence at least $i$ heavy bits, and has at most $6-i$ variables. In $64f$, substituting $x_s=(1-\chi_s)/2$ therefore leaves a factor $2^i$. Parseval requires

$$\sum_S 4^i z_S^2=32^2=1024.$$

## A signed layer sum

Let $Y_{kt}$ be the 16 integer multipliers in [degree6.py](degree6.py), zero elsewhere. Put $L=\sum_x Y_{k(x),t(x)}F(x)$ where $k,t$ count active heavy and ordinary bits. At $(0,0)$ the sign is positive, at $k+t=1$ negative, and elsewhere the contribution of each point is at least $-32|Y_{kt}|$. Summing with multiplicities $\binom3k\binom{10}t$ gives $L\ge202752$.

For a fixed frequency with $j$ marked positions among $n$, the sum of its character over the layer of weight $t$ is

$$K(n,j,t)=\sum_{r=0}^{\min(j,t)}(-1)^r\binom jr\binom{n-j}{t-r}.$$

Thus $L=\sum_S d_{ij}z_S$, with $d_{ij}=2^i\sum_{k,t} Y_{kt}K(3,i,k)K(10,j,t)$. Set $p_{ij}=\max_{z\in\mathbb Z}(d_{ij}z-144\cdot4^i z^2)$. Concavity puts the maximum at the floor of $d_{ij}/(288\cdot4^i)$ or the next integer, including for negative $d_{ij}$. Summing $p_{ij}$ with multiplicities $\binom3i\binom{10}j$ over $2i+j\le6$ gives 44064. Consequently

$$\sum_S 4^i z_S^2\ge (L-44064)/144\ge1102>1024,$$

a contradiction. Run `python3 -IB degree6.py` for both integer sums. The multipliers were found by linear programming with supporting lines to the integer square function. Their validity requires only the arithmetic above. This rules out the final degree-six weight list in the [weighted search](../c37-weighted/README.md). The unrestricted nineteen-bit problem remains outside this argument.
