# Target statement (priority screen, 2026-12-15)

## Exact statement

**Brenti's conjecture (Conjecture 2.12 of the 2024 problem paper; originally Conjecture 6.10).** The search-snippet wording of arXiv:2410.09897v1 is:

> the matrix $A := (A(n+1,k))_{n,k\in\mathbb N}$ is totally positive

Here $A(n,k)$ is the Eulerian number of $S_n$ by descents, and "totally positive" means that every minor is $\ge 0$. The same snippet reports a check that $(A(n+1,k))_{0\le n,k\le 44}$ is TP. Secondary restatements agree. Chen–Deb–Dyachenko–Gilmore–Sokal give "Conjecture 1.1 ([3, Conjecture 6.10]). The clean Eulerian triangle A is totally positive." Mao gives "A long-standing conjecture of Brenti [4, Conjecture 6.10] states that the Eulerian triangle is totally positive."

**Verbatim status:** I could not open the primary PDF this session; WebFetch to both `samuelfhopkins.com` and `arxiv.org` failed with ENOTFOUND. The quotations above are search snippets. The repository pins the same statement at [Brenti, OPAC proceedings p. 10](https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10), and this session did not re-read that page.

**Campaign target (order five).** This is `v2/bank/open/brenti-order5.json`, with $E(n,k)=A(n+1,k)$ counting permutations of $n+1$ letters with $k$ descents. For all integers $0\le a_0<\dots<a_4$ and $0\le b_0<\dots<b_4$,
```math
\det\big(E(a_i,b_j)\big)_{0\le i,j\le 4}\ \ge 0 .
```
Together with the lower orders, this is TP$_5$ of the Eulerian triangle. Order $\le3$ is Mao's preprint. Order 4 is unreviewed (the repository's `order-four.md`, plus Mao's Remark 1.2, which does not claim a proof).

**Convention check.** Whether $A(n,k)$ counts $k$ or $k-1$ descents only adds or removes a zero column, which does not change total nonnegativity. This ambiguity therefore does not change the theorem.

## Source

- F. Brenti, *Some open problems on Coxeter groups and unimodality*. arXiv:2410.09897v1 (13 Oct 2024); Proc. Sympos. Pure Math. 110 (2024), 23–37 (OPAC 2022). Conjecture 2.12, proceedings PDF p. 10 (repository pin). Conjecture 2.13 there is "monotone total positivity", which implies 2.12.
- Original numbering: Conjecture 6.10 in Brenti's 1995/96 total-positivity survey. Snippets cite it as "[3]/[4]/[11]/[25], Conj. 6.10" and date it "Brenti '96". From memory, and not confirmed by any snippet, it is *The applications of total positivity to combinatorics, and conversely*, in *Total Positivity and its Applications* (Gasca–Micchelli, eds.), Kluwer 1996. Some sources instead cite Brenti, *Combinatorics and total positivity*, JCTA 71 (1995) 175–218.

## Scope

- **Full resolution** means TP of all orders, i.e. Brenti's conjecture.
- **This target** is TP$_5$, a fixed-order case. By the harness Fekete reduction C3 (`v2/runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md`), it is equivalent to $D_m(n,k)=\det(E(n+i,k+j))_{i,j<m}>0$ for all $m\le5$ and $0\le k\le n$. C4 already certifies $n+m-1\le600$.
- **Useful partial results:**
  1. A certified order-kernel inequality $K_{m,a_0}\ge0$, which gives $D_m(n,k)\ge0$ for all $n\ge a_0-1$.
  2. An independent re-proof of orders 3 and 4 by the same route.
  3. A uniform "eventual TP$_m$" theorem for B-splines of consecutive orders, i.e. an extension of Karlin–Proschan beyond TP$_2$ for the uniform law.
