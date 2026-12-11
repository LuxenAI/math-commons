# A mod-eight completion obstruction at period 59

<!-- digest -->
At period 59, the difference over the four-element field of any ternary Legendre pair, if conjugate-reciprocal, has **weight at least 18**. All five primitive-zero orbits through weight 17 fail the mod-eight completion equations. Across the five orbits the search tested 343,539,712 orientation/profile systems, each inconsistent even in a binary relaxation. The orbit classification, linear lifting proof and exact replay use no spectral or ideal-norm sieve. Unrestricted existence at 59 remains open.
<!-- /digest -->

## The physical completion

Use the [centered difference representative](two-changes.md#precisely-how-the-obstruction-can-fail-at-59) and let $m$ denote its ordinary cube-root lift on its support $S$, with zero elsewhere. At the positive positions $1,6,10,16,19,24,29$ the respective values are $1,\omega^2,1,\omega,\omega,\omega,\omega$. Negative positions carry the conjugates. Thus $m^\dagger=m$, where the dagger conjugates coefficients and reverses positions. Common dilation, multiplication by a phase and the common translation used to center the difference preserve the pair equations.

On $S$ the difference in characteristic two determines the missing letter $m_i$. The two letters are therefore $m_i\omega$ and $m_i\omega^2$ in one of two orders. Write $A$ for $m$ restricted to the sites taking the negative order, $\delta=m-2A$ and $T$ for the common root at each unchanged position, with zero on $S$. Then $X+Y=2T-m$ and $X-Y=(\omega-\omega^2)\delta$. The pair equations imply
$$
 (2T-m)(2T-m)^\dagger+3\delta\delta^\dagger=240-4J.
$$
All calculations are in the cyclic group ring, with $J=\sum_{j=0}^{58}Z^j$ and integers denoting multiples of the identity.

Each normalized-composition row has a root sum equal to minus its deficient root. Independent phase normalizations used to put $m$ in its canonical form may give different deficient roots. Here $m(1)=-1$ since $m$ contains four 1s, five $\omega$s and five $\omega^2$s. Thus $\delta(1)\equiv1$ in $\mathbb F_4$. The deficient roots differ, and their difference divided by $\omega-\omega^2$ must be a signed cube root. Only $\pm1$ reduce to 1. Exchange the two rows to take $\delta(1)=1$. The ordered sums are then $X(1)=-\omega^2$, $Y(1)=-\omega$. Consequently $T(1)=0$, with precisely 15 copies of each root among the 45 unchanged positions. The 14 signs give 1,126 assignments with $\delta(1)=1$. The final linear rejection already holds before enforcing the 15-of-each condition.

## The two linear systems

Reduce coefficients modulo two to work in $\mathbb F_4$. Define the trace profiles $h=T+T^\dagger$ and $b=A+A^\dagger$ in this field. Their supports are disjoint. On each changed pair $\{i,-i\}$ the trace $b$ is $m$ if exactly one of the two signs is negative, and zero otherwise. Expanding the physical equation and reducing modulo four gives
$$m(h+b)=0.$$
Here and below the modulus in the names of the two systems refers to the displayed physical equation with right-hand side $240-4J$. The original pair autocorrelation has been multiplied by two in that equation.

The free trace coordinates are one bit at the unchanged center and two bits on each of 22 unchanged reflected pairs. At both ends of each such pair, the trace-zero value permits three root choices. A nonzero trace permits two. The binary matrix multiplying the profile by $m$ has rank 29 and nullity 16 on these 45 coordinates. The 1,126 sign assignments give 64 distinct $b$. For each, every solution $h$ is enumerated once as a particular solution plus the null space.

At a fixed profile write $\widehat v$ for the coefficientwise lift of a field word to zero or a cube root. Let $c$ equal $m$ on a changed pair when both its signs are negative and zero otherwise. At unchanged positions with $h_i=0$, write $z_i=T_i$, and put $z_i=0$ elsewhere. In the **integer** ring,
$$T+T^\dagger=-\widehat h+2z,\qquad A+A^\dagger=\widehat b+2c.$$
For the first equality, two distinct cube roots sum to the negative of the third. Two equal roots sum to twice that root. The center obeys the same rule. Since $h$ and $b$ are disjoint, these identities give
$$ (T+T^\dagger)+3(A+A^\dagger)=-\widehat{h+b}+2z+4\widehat b+6c.$$

Let $R=XX^\dagger+YY^\dagger-120+2J$ be the original autocorrelation residual. The trace equation makes all its coefficients even. Expanding before reducing gives the next condition in $\mathbb F_4$,
$$
 R/2\equiv TT^\dagger+m^2+AA^\dagger+J+
       \frac{m\widehat{h+b}}2 + m(z+c)=0 .
$$
The half-product is performed in the integer Eisenstein ring and then reduced. Its divisibility by two is exactly the first linear system. The code computes both binary digits of its coefficients in the basis $1,\omega$.

Choose one allowed baseline $T_0$. For a second choice set $P=T-T_0\bmod2$. It is Hermitian because the trace is fixed. Its contribution to the change in $R/2$ is the binary linear expression
$$ P^2+hP+mP_0, $$
where $P_0$ is the restriction to unchanged positions with $h_i=0$. Indeed the norm change is $P^2+(T_0+T_0^\dagger)P$ in characteristic two, and $z-z_0=P_0$. Squaring is binary linear in this commutative ring. The last term accounts for the carry from the previous binary digit.

At a nonzero-trace pair there is a single binary variable. At a zero-trace pair use two bits to vary the coefficient on one side, with its conjugate on the other. Allowing all four field values here enlarges the space by admitting a zero root. At the center, trace zero forces 1 and trace one permits $\omega,\omega^2$. The enumerator solves the affine system in these variables for each orientation and profile. It rejects when the residual is outside the span of the columns.

| Quantity | Exact count |
|---|---:|
| Oriented missing-root sign patterns after row exchange | 1,126 |
| Trace-pattern groups | 64 |
| Trace profiles per group | 65,536 |
| Distinct profile matrices tested | 4,194,304 |
| Profile and sign systems tested | 73,793,536 |
| Consistent systems | **0** |

## All five orbits through weight 17

The same two systems apply with a changed center. Its missing letter must be 1. Its sign contributes to the principal equation, and it belongs to $c$ precisely when the center takes the negative sign. It contributes nothing to $b$. There is no common-letter variable at a changed center.

For any Hermitian missing-root word, $m(1)$ is an integer. If it is odd then $\delta(1)=1$ after exchanging rows, as above. In this case $T(1)=(m(1)+1)/2$. If $m(1)$ is even then $\delta(1)=0$, since the other possibilities are signed units. Both rows then have the same deficient root $r$ and $T(1)=m(1)/2-r$. In this branch the solver normalizes the sign at the first supported site to be positive under row exchange. The final composition check allows any deficient root and tests each full word for counts $19,20,20$. The weight-15 and weight-16 orbits exercise the even branch with $m(1)=0$ and $4$. No final composition test is reached in any of the five scans.

The following inputs specify centered representatives. At positive position $j$, bit $j-1$ in LOW is the coefficient of 1 and bit $j-1$ in HIGH is the coefficient of $\omega$ over $\mathbb F_2$. A set bit in both masks denotes $\omega^2$. The negative coefficients are their conjugates. The center column is its literal letter, 0 or 1.

| Orbit | Center | LOW | HIGH | $m(1)$ |
|---|---:|---:|---:|---:|
| 14 | 0 | 545 | 277119008 | −1 |
| 15 | 1 | 134217761 | 201328130 | 0 |
| 16 | 0 | 72484865 | 133126 | 4 |
| 17a | 1 | 4210691 | 34226690 | −1 |
| 17b | 1 | 6348833 | 6340644 | −1 |

| Orbit | Normalized orientations | Trace groups | Binary rank | Nullity | Distinct profiles | Orientation/profile tests | Soluble |
|---|---:|---:|---:|---:|---:|---:|---:|
| 14 | 1,126 | 64 | 29 | 16 | 4,194,304 | 73,793,536 | 0 |
| 15 | 1,126 | 64 | 28 | 16 | 4,194,304 | 73,793,536 | 0 |
| 16 | 2,184 | 120 | 28 | 15 | 3,932,160 | 71,565,312 | 0 |
| 17a | 7,592 | 128 | 29 | 13 | 1,048,576 | 62,193,664 | 0 |
| 17b | 7,592 | 128 | 29 | 13 | 1,048,576 | 62,193,664 | 0 |

Every listed sign group has a consistent mod-four trace system before the mod-eight test. The [short difference census](two-changes.md#precisely-how-the-obstruction-can-fail-at-59) excludes all primitive-zero shapes below 14 and gives one, one, one and two orbits at weights 14, 15, 16 and 17. It also explains why a reciprocal difference with no primitive zero cannot come from a pair at 59.

There is an independent way to reconstruct the last four orbit representatives. Fix one of the nonzero reflected position pairs at $\{1,-1\}$ by a power of the positional dilation 4. This dilation is transitive on the 29 reflected pairs and preserves the chosen primitive factor. Try each of the three nonzero positive coefficients there and each center value. Divide the remaining six or seven supported positive positions into the three smallest and the other three or four. Tabulate the field value of every signed triple on positions $2,\ldots,29$ and join each remaining tuple to the required remainder. Requiring the first tuple to end strictly before the second begins gives each anchored assignment once. The four center/pair-count combinations $(0,7),(1,7),(0,8),(1,8)$ gave respectively 7, 7, 8 and 16 anchored words, which reduce under powers of 4 to 1, 1, 1 and 2 orbits. The code verifies that the degree-29 polynomial used for the remainder, multiplied by its coefficientwise conjugate, is $\Phi_{59}$ and that the order of 4 modulo 59 is 29.

## Replay and controls

The [single-thread C++ search](reciprocal59-completion.cpp) accepts an optional first group, exclusive last group and maximum profiles per group. With no arguments it checks the whole weight-14 orbit. Select another named orbit or supply a generic representative using `--word CENTER LOW HIGH`. For custom input the sign mask is 64 bits. A changed-center sign goes last. The witness positions in the code are ordered as above, with the positive sign bit before its negative-position partner. A set bit means a negative orientation.

The [independent Python controls](reciprocal59-completion.py) use the actual ternary letters, obtain the Eisenstein residual by direct directed-difference counts, and compute their own trace basis with a different pivot order. For each named orbit, in each of four profile samples they exhaust an 81-word domain at the first stage and a 36-word domain at the second stage. They compare the complete sets accepted for planted targets by literal arithmetic and by elimination. Every allowed variation is checked against the mod-eight linear formula, and omitting the zero-trace carry changes at least one prediction in every sample.

```sh
D=$(mktemp -d)
c++ -O3 -std=c++17 reciprocal59-completion.cpp -o "$D/completion"
for orbit in 14 15 16 17a 17b; do "$D/completion" --orbit "$orbit" || exit 1; done
"$D/completion" --word 0 545 277119008 0 128 0
python3 -IB reciprocal59-completion.py --discover --orbit all
```

The weight-14 summary on standard output has SHA-256 `dab3710b200f78b6c1dbde489a25a253a7f695b62d60f21fb483227abbca4f76`. Per-group counts are written to standard error. A zero final argument runs the principal and trace consistency checks for the selected groups with zero profiles visited. The custom command above checks the counts for 14 before testing any mod-eight systems.
