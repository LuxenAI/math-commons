# A six-root family attaining the one-coset ceiling at conductor 420

**Family submitted for review.** For every integer n>1 relatively prime to 30, the real cyclotomic integer

$$\alpha_n=-\sqrt3\cos(\pi/n)-\sqrt5\sin(\pi/n)$$

has minimum length six, conductor 60n and intrinsic deficiency eight. At n=7 its six summands lie in a single coset of μ₂₁₀. It therefore attains the upper bound eight for a shortest six-term presentation in that class.

## Six terms and their minimum length

Take ζₘ=exp(2πi/m), v=ζ₆, z=ζ₅, w=ζₙ⁻¹ and ξ=ζ₂ₙ. Set

$$A=v+z+z^{-1},\quad C=v+z^2+z^{-2},\quad B=A+wC.$$

The identities 2v−1=i√3, z+z⁻¹=(√5−1)/2 and z²+z⁻²=(−√5−1)/2 give αₙ=iξB. Thus B is a sum of six roots in μ₃₀ₙ, and twisting preserves minimum length. A and C are Galois conjugates in Q(ζ₃₀). The root-of-unity multiple iA is Herbig's length-three example. His Theorem 3 also rules out length two using its deficiency four. Hence both coefficients have length three. [Herbig, §§3–4](https://arxiv.org/html/2508.16732v1#S4)

To add their lengths across the two occupied columns, fix a prime power qᵃ exactly dividing n. Every such q is at least seven. In Q(ζ₃₀ₙ), write w=ζ_{qᵃ}ᵉη with q∤e and η of order dividing n/qᵃ. Use the expansion at q over Q(ζ_{30n/q}). The first term occupies the constant column. For a>1 the other occupies the column indexed by e mod q, with any multiple-of-q part absorbed into its coefficient. For a=1 use the two columns at 0 and e. Their nonzero coefficients are A and a root-of-unity multiple of C. Loxton's length-additivity theorem applies without a support restriction when a>1 and to at most (q−1)/2 nonzero columns when a=1. Here 2≤(q−1)/2. Thus ℓ(B)=3+3=6, including presentations using roots of arbitrary orders. [Loxton, Theorem 2](https://doi.org/10.4064/aa-26-2-159-174) · [Malik–Stan–Zaharescu, Lemma 5.1](https://sites.math.rutgers.edu/~am2365/MSZ.pdf#page=12)

## Field, conductor and deficiency

Put K=Q(ζₙ)=Q(ξ) and E=K(√3,√−5). The biquadratic field Q(√3,√−5) lies in Q(ζ₆₀) and has trivial intersection with K because gcd(60,n)=1. Thus [E:Q]=4φ(n), and distinct radical basis coefficients can be compared over K. We have

$$2\alpha_n=-\sqrt3(\xi+\xi^{-1})+\sqrt{-5}(\xi-\xi^{-1}).$$

Any automorphism of E fixing αₙ must send ξ+ξ⁻¹ to itself or its negative. The latter would send the primitive 2nth root ξ to −ξ or −ξ⁻¹, both of order n since n is odd. Hence it fixes √3 and sends ξ to ξ or ξ⁻¹. The coefficient of √−5 then forces its sign. This leaves exactly two choices, the identity and complex conjugation. Consequently Q(αₙ)=E⁺, of degree 2φ(n).

The conductor divides 60n. The real field E⁺ contains √3 of conductor 12, and K⁺ of conductor n. Indeed K⁺ has degree φ(n)/2; for every prime q dividing n the maximal smaller divisor n/q has φ(n/q)≤φ(n)/6, making containment in Q(ζ_{n/q}) impossible. Cyclotomic intersection yields the claimed conductor n. Finally choose an automorphism of Q(ζ_{60n}) that acts trivially at 12n and nontrivially on √5 at 5, which is possible by coprimality. It reverses √−5 while fixing √3 and ξ, so moves αₙ. Therefore 5 also divides the conductor. It follows that c(αₙ)=60n. The deficiency is φ(60n)/(2φ(n))=8.

For n=7 the conductor is 420, the field degree is 12, and each of the six summands of α₇ is a common root times an element of μ₂₁₀. The proof of attainment does not use the finite calculation that gives the upper bound.
