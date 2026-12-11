# Reflections of corresponding colors for a binary quotient

At period 53, suppose two physical ternary words satisfy $Y=UX$ modulo two
after a phase rotation and a translation of the second word, where $U$
has binary coefficients and $UU^\dagger=1$. If the same color has a
nonempty proper reflection-symmetric set of sites in each normalized word,
then $U$ is a monomial. In particular, a nonmonomial binary quotient is
impossible if both deficient classes are reflected, even about different
centers. This applies to every binary unitary quotient at 53, including
the [quartic-coset family](binary-unitary-53-quartic.md).

## Matching the colors

Use $R=\mathbb F_2[Z]/(Z^{53}-1)$ for masks, and write $*$ for reversal
of exponents. For a binary polynomial $U$, its Hermitian conjugate is
$U^*$. Its principal value is 1 by unitarity. Apply $U$ separately to
the three input indicator masks. Their sum is the all-ones mask.
Three overlapping output bits at any site would give the zero field
letter, since $1+\omega+\omega^2=0$. Physicality therefore gives exactly
one bit, the indicator of the corresponding output color. In particular
the masks under consideration satisfy $B=UA$. With multiplicities
$17,18,18$, evaluation at 1 of the entire phase word gives the deficient
letter. Thus $Y(1)=X(1)$ identifies the deficient classes after the phase
normalization. Rotation of the alphabet renames a class, and translation
of a word translates its reflection center.

## Recovering a reflected mask

For any corresponding masks,
$$
BB^*=UU^*AA^*=AA^*.
$$
This expression is invariant under independent translations of the two
masks. Translate each reflection center to zero to obtain $A_0^*=A_0$
and $B_0^*=B_0$. Then $A_0^2=B_0^2$. In the binary cyclic ring of odd
length, squaring sends the coefficient at $j$ to $2j$, a permutation of
the sites. Consequently $A_0=B_0$: the original masks differ by a
translation $B=Z^k A$, where $k$ is the difference of the centers.
This translate conclusion holds at every odd length.

At 53 the order of 2 is 52: $2^{26}=-1$ and $2^4=16$ modulo 53.
The primitive cyclotomic polynomial is therefore irreducible over
$\mathbb F_2$. A nonempty proper mask cannot vanish in its field, since
its polynomial has degree at most 52 and is neither zero nor the all-ones
polynomial. Cancel $A$ there in $(U-Z^k)A=0$. At the principal factor,
$U(1)=1$ already. The two factors give $U=Z^k$ in the ring.
For the deficient mask one can also cancel in the entire ring, since
the odd weight gives $A(1)=1$. The primitive-factor argument handles
even-sized majority classes as well.

The same cancellation proof applies at any odd prime where 2 has full
multiplicative order, provided the corresponding color mask is nonempty
and proper. At other odd lengths, the mask-translation conclusion still
holds; cancellation requires information about the factors supporting $A$.

## Small-ring check

At period 11 the [control](binary-unitary-reflection-control.py)
enumerates all 33 binary unitary operators and all 682 nonconstant
reflected masks. It finds 3,751 even-size and 3,751 odd-size reflected
images, all from the 11 monomial operators. Every co-reflected image
has the same centered mask as its input. If the two centers are $a,b$,
the control also checks $U^*=Z^{2(a-b)}U$ and $U^2=Z^{2(b-a)}$ directly
in the cyclic ring.

~~~sh
python3 -IB binary-unitary-reflection-control.py
~~~
