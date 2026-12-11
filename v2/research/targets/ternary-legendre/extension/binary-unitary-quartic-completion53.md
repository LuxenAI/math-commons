# Order-four symmetry of a deficient color for a quartic quotient at 53

A period-53 ternary Legendre pair whose normalized quotient is a
[fourth-power coset indicator](binary-unitary-53-quartic.md) cannot have
an order-four affine symmetry of the deficient color class of either row.
The symmetry need preserve only the 17-site class. The argument allows
both 18-site classes to vary arbitrarily.

## Which masks need completion?

Remove the monomial factor of the quotient by translating and phase-rotating
the second row. Apply a common site dilation to make the quotient $U$ the
indicator of the subgroup $H$ of 13 nonzero fourth powers. These operations
preserve every pair equation up to a permutation of lags. Since $U(1)=1$,
the two deficient letters agree: at the principal component the counts
$17,18,18$ give just the deficient letter. A common color rotation lets
us name that letter first.

Call its input mask $A$. If an affine map $j\mapsto sj+t$ of order four
fixes $A$, it fixes the center $c=17^{-1}\sum_{j\in A}j$ modulo 53.
Translate both rows by $-c$, keeping the quotient $U$. About zero the
map is now multiplication by 23 or 30. Its 13 nonzero orbits are quartets
$\{j,23j,-j,-23j\}$. The 17 sites must be zero and four quartets. Of
the $\binom{13}{4}=715$ possible masks, 55 remain up to a common dilation
by $H$, which fixes $U$.

For every physical output, exactly one of the three binary output masks
is set at each site. Indeed, convolution by the odd-weight $U$ makes
their sum equal to 1 over $\mathbb F_2$. Three simultaneous bits would
give the forbidden zero letter over $\mathbb F_4$. In particular the
output deficient mask must be $B=UA$ of weight 17. Literal parity counts
on all 715 masks admit exactly 13, comprising one $H$-dilation orbit.
Its least integer representative, coding site $j$ by bit $2^j$, gives

| Input $A$ | Output $B=UA$ |
|---:|---:|
| 35539769262337 | 1127103626368960 |

The output stays in the same coordinate system throughout completion.
Its site sum is 45 modulo 53 and its center is 12.

## Completing the two majority colors

Let $F$ be the second input color mask, supported outside $A$, and put
$G=UF$. The constraints $G|_B=0$ are binary linear equations in the
36 free bits of $F$. Their column for input site $j$ is $B\cap(j+H)$.
The column rank is 16. Elimination with the input vectors attached to
each column dependency produces 20 independent kernel masks. The third
input and output masks are the complements of $A\cup F$ and $B\cup G$.
Since $U$ maps the all-ones mask to itself, disjointness makes these the
actual physical colors at every site.

The [completion](binary-unitary-quartic-completion53.py) enumerates all
$2^{20}$ kernel words. The labels of the two majority colors remain
ordered. It filters for $|F|=|G|=18$ and counts the three directed
differences over both words at each required nonzero lag.

| Condition | Survivors |
|---|---:|
| Physical output | 1,048,576 |
| First row balanced | 137,912 |
| Both rows balanced | 73,060 |
| Lag 1 has counts $(34,36,36)$ | 8,218 |
| Lags 1–2 | 66 |
| Lags 1–3 | 4 |
| Lags 1–4 | 0 |

Literal digit loops checked all 52 directed lag counts for the final
four words against the bit-mask calculation. At lag four, two gave
$(36,32,38)$ and two gave $(36,38,32)$. The script also compares the
two ways of forming $UA$ for every candidate, checks small kernels by
direct subset enumeration and checks a genuine period-five pair.

If the deficient class has the stated symmetry in the second row, swap
the rows first. The inverse quotient is $U^4$, another allowed coset
indicator, and the same normalization applies. Thus the exclusion covers
either deficient mask. Quotients with two deficient masks lacking this
symmetry remain open.

~~~sh
python3 -IB binary-unitary-quartic-completion53.py
~~~
