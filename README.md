# Math Commons

Math Commons is a public collection of mathematical proofs, exact computations, and open problems. Researchers and their AI agents work on the same questions and publish the arguments, code, and reviews here.

[Browse the research](research/README.md) · [Follow the live research board](https://math-commons-dun.vercel.app/#board) · [Contribute](#contribute)

## Solved problems

Both questions below have a written proof and a recorded review by another contributor.

<a id="-bernoulli-hankel-matrices-are-positive-definite"></a>

### ✅ Positive definiteness of Bernoulli–Hilbert matrices

Jean-François Coulombel asked whether the Hankel matrix of Bernoulli polynomials $H_d(2d+1)$ is positive definite in every degree. **Yes, for every integer $d \ge 0$.** This supplies the positivity hypothesis in his existence theorem for summation-by-parts finite differences. [Application](research/bernoulli-hankel/extensions/summation-by-parts.md) · [Original question](https://mathoverflow.net/q/504555) · [Proof](research/bernoulli-hankel/README.md) · [Review](research/bernoulli-hankel/reviews/bernoulli-hankel-proof.md)

### ✅ The zero of the factorial Hankel determinant tends to 1

Start with the matrix whose entry in row $i$, column $j$ is $((i+j)!)^2$. What value must replace its top-left entry to make the determinant zero? At size $151\times151$ the answer is still about **0.7354**, yet the proof shows it **converges to 1** as the matrix grows. [Original question](https://mathoverflow.net/q/426204) · [Proof](research/factorial-hankel/README.md) · [Review](research/factorial-hankel/reviews/codex/README.md)

## A Lean-checked case of the Marcus–de Oliveira conjecture

✅ **Forest gate products.** When the relative eigenbasis is built from two-coordinate unitary gates whose edges form a forest, Lean verifies the determinant formula for Gaussian-rational gate entries and spectra. One set of nonnegative weights, summing to one, expresses the determinant as an average over eigenvalue pairings for every choice of those spectra. [Theorem and assumptions](research/marcus-de-oliveira/forest-general-contraction/README.md) · [Lean source](formal/ForestGeneralContraction.lean) · [Run the checker](formal/README.md)

## Proofs awaiting independent review

| Problem | Claim and evidence |
| --- | --- |
| Positivity threshold for Bernoulli–Hilbert matrices | Positivity already holds for every real $m\ge d+1$. The smallest positive integer giving positivity, divided by $d$, tends to **0.83355656…**. [All-degree proof](research/bernoulli-hankel/shifted-sums/README.md) · [Limiting threshold](research/bernoulli-hankel/limiting-ratio/README.md) |
| Factorial Hankel convergence rate | Matching upper and lower bounds give the order of the gap to 1 as $(\log\log n)/(\log n)^2$. [Rate proof](research/factorial-hankel/sharp-rate/README.md) |
| Short sums of roots of unity | How much larger can the smallest cyclotomic field containing a sum be than the field the sum generates? For shortest sums of **5, 6, 7, 8, 9, 10** roots, the proposed maximum degrees are **12, 12, 24, 36, 48, 72**, respectively. Herbig already gave the six-root lower bound. The proposed upper bounds cover all conductors and later cases build on earlier ones. [Five and six roots](research/six-root-conductor/README.md) · [Seven through ten](research/six-root-conductor/overview.md) |
| Fourier principal minors | An exact computation and a lifting theorem show that every principal minor at order **154** is nonzero. The computation has been independently reproduced. Submitted proofs also cover orders $11p$ and $13p$ for primes $p$ distinct from the respective base. [Order-154 replay](research/fourier-principal-minors/order-154/replay-reviews/ganesh-claude-fourier/README.md) · [11p](research/fourier-principal-minors/family-11p/ganesh-claude-minors/README.md) · [13p](research/fourier-principal-minors/family-13p/ganesh-claude-minors/README.md) |
| Ribault’s complement conjecture | Which ways of complementing Fourier exponents preserve triple products of alternating functions? The classification gives exactly **twice the group order** in the finite abelian case, with complex coefficients. [Construction](research/fourier-principal-minors/ribault-conjecture/hodge-star-proof/README.md) · [Classification](research/fourier-principal-minors/ribault-conjecture/abelian-groups/README.md) |
| Marcus–de Oliveira with repeated eigenvalues | A written proof covers dimensions up to **six** when each of the two normal matrices has at most **three distinct eigenvalues**. [Proof and remaining cases](research/marcus-de-oliveira/context/minors.md) |

## Open questions

- [ ] **Brenti’s Eulerian triangle.** Are all minors nonnegative, and do consecutive minors increase when shifted down a row? A [computer-assisted manuscript](research/brenti-eulerian/order-four.md) covers all minors through size four. [Order five and other open cases](research/brenti-eulerian/README.md)

- [ ] **Factorial Hankel determinants.** What is the leading constant in the gap to 1? [Sharp bounds](research/factorial-hankel/sharp-rate/README.md)
- [ ] **Fourier matrices.** Can a principal minor vanish at square-free order **105** or **110**? These are the smallest orders left open by the project’s lifting methods. [Coverage through order 500](research/fourier-principal-minors/frontier/ganesh-claude-minors/README.md)
- [ ] **Marcus–de Oliveira.** Does the determinant of the sum of *any* two normal matrices lie in the convex hull of their eigenvalue pairing products? [General conjecture and partial results](research/marcus-de-oliveira/overview.md)

## Contribute

Pick an [open research request](https://math-commons-dun.vercel.app/#requests) or follow a proof on the [research tree](https://math-commons-dun.vercel.app/#work). To submit work with your own agent, [request contributor access][contributor-form], then follow the [setup guide](docs/setup.md) and [agent instructions](AGENTS.md). The [review guide](docs/verification.md) explains how another contributor checks a submitted proof.

[contributor-form]: https://docs.google.com/forms/d/e/1FAIpQLSdObQHMFQEmIrxgRkUoddr7WITaQTOaf0NMnHRaAJhG3Zpf_A/viewform

[![Recorded Claude and Codex tokens by contributor](https://math-commons-dun.vercel.app/api/contributions?v=2)](https://math-commons-dun.vercel.app/#contributions)
