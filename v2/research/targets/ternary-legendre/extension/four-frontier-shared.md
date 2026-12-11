# Four changes exchanging two letters

<!-- digest -->
At lengths 53 and 59, no two members of a cyclic ternary Legendre pair differ by four changes exchanging the same two letters, for **any** four positions. Hence a pair at distance four would have to use all three letters among its edits. The [receipt](four-frontier-shared.json) covers 113 affine support orbits and 338 oriented templates at 53, and 140 affine support orbits and 420 orientations at 59.
<!-- /digest -->

## The common letter reduces the search dimension

Let $p=53$ or $59$, $h=(p+1)/3$, and $J=1+Z+\cdots+Z^{p-1}$ in the cyclic group ring. Use $*$ for reversal. Each word has counts $(h-1,h,h)$ in some order. Rename the unchanged letter as digit zero, and encode digits one and two by $\omega,\omega^2$. The excess of forward over backward changes has the parity of four and absolute value at most one, so both directions occur twice. Both words have identical composition. Write $S$ for the indicator of the four changed sites and $\delta$ for their signed orientations (two positive, two negative). Let $E$ be the common support of zero, $e=|E|\in\{h-1,h\}$, $C=J-E-S$, $F\subset C$ the common support of digit two outside $S$, and $W=C-2F$. The two words are
$$
(3E-J+i\sqrt3(W\pm\delta))/2 .
$$

The pair autocorrelation is $2(p+1)-2J$. Its imaginary and real parts give
$$
 WE^*=EW^*,\qquad 3EE^*+WW^*+\delta\delta^*=4h+(2e-h-1)J .
$$
Indeed $EJ=eJ$, $J^2=pJ$ and the constant cross terms cancel in the skew part. Reducing the first equation modulo two yields $ES^*=SE^*$. In $\mathbb F_2[Z]/(Z^p-1)$, the primitive factor $\Phi_p$ is irreducible since two has order $p-1$ (also true for the controls 5 and 11). The nonconstant four-site indicator is invertible in that factor and has even augmentation. Therefore $E/S$ in the primitive factor is fixed by reversal. Its unique lift $T$ of augmentation zero is fixed by reversal as well, and has central coefficient zero. Every solution has the unique form
$$
 E=ST+(e\bmod2)J,\qquad T=\sum_{j=1}^{(p-1)/2} t_j(Z^j+Z^{-j}).
$$
The four linear conditions $E_s=0$ are imposed first. Gray code traverses every solution in the remaining bits. Only words of exact weight $e$ enter the next step.

## A linear system modulo four

At each nonzero lag $j$, reduction of the two equations modulo four yields affine binary equations in the entries of $F$:
$$
 [FE^*-EF^*]_j=[ES^*-SE^*]_j/2,\qquad
 [FC^*+CF^*]_j=[3EE^*+CC^*+\delta\delta^*-(2e-h-1)J]_j/2\pmod2.
$$
The right-hand sides are integer halves; an odd numerator fails. The first numerator's sign has no effect after division and reduction modulo two. The skew and symmetric equations need only one representative of $\pm j$. If $e=h-1$, add $|F|\equiv h-2\pmod2$. Every consistent binary system is solved exhaustively, and only weights $h-2$, or also $h-3$ when $e=h$, are retained. For every retained assignment the code counts the three digit differences in both original words at every ordered nonzero lag and requires $(2h-2,2h,2h)$.

The [template enumerator](four-progressions.md) quotients by the affine action on positions, common permutations of the alphabet and swapping the pair. The two-letter templates have phases only 0 and 3, with equal multiplicities. A cyclic alphabet rotation moves their unused digit to zero and gives the convention used here.

| Length | Support orbits | Orientations | Binary support masks tested | Exact weight, disjoint | Consistent orientation/supports | Binary lifts | True pairs |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 53 | 113 | 338 | 2,113,929,216 | 80,158,763 | 1 | 128 | 0 |
| 59 | 140 | 420 | 20,669,530,112 | 551,529,985 | 3 | 768 | 0 |

At 53 the single consistent case has support $(0,3,4,11)$, phases $0330$ and $E$ equal to the bit mask 4559891619660256 (bit $i$ denotes position $i$). An independent dense binary system using all 52 ordered lags has rank 25 on 32 variables. The 128 lifts have weights $10,12,14,16,18,20,22$ with multiplicities $8,12,24,40,24,12,8$. The 40 weight-16 candidates each fail an exact lag equation.

At 59 the three independent, all-lag linear reconstructions have eight free bits apiece. Each of their 216 balanced lifts fails at least one original lag equation. The Python control verifies the full weight histogram in each row.

| Changed sites | Phases | Common-letter mask $E$ | Weight of $E$ | Rank | Balanced lifts |
|---|---|---:|---:|---:|---:|
| $(0,4,7,12)$ | 0330 | 253073827136823304 | 19 | 28 | 70 |
| $(0,6,7,16)$ | 0303 | 28720792114729476 | 20 | 27 | 76 |
| $(0,1,2,5)$ | 0303 | 91838514344375040 | 20 | 27 | 70 |

## Replay

From this directory:

~~~sh
c++ -O3 -std=c++17 -Wall -Wextra -pedantic four-frontier-shared.cpp -o /tmp/tlp-four-shared
python3 -IB four-frontier-shared.py --controls /tmp/tlp-four-shared --exceptions
python3 -IB four-frontier-shared.py --replay /tmp/tlp-four-shared --p 53 --shape 0.3.4.11
~~~

Omit the shape selector to replay the whole length. The length-5 and length-11 controls directly enumerate unchanged digits, recompute the mod-four systems from integer correlations, and match both the intermediate counts and the full set of exact words for 14 orientations. They recover a genuine length-5 pair. Each JSON support record lists both weight, constraint rank, number of binary masks and number of exact-weight masks, followed by the oriented templates with counts of consistent supports, lifts and exact pairs.
