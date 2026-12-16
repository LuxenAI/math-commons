# Citation pass, return value (workflow wf_941bce6b-750)

Structured return of the citation agent that wrote CITATIONS.md. Same operator.

## verdict

eligible

## statement_verbatim_found

False

## l4_pinned

False

## prior_art_conflict

False

## details

I wrote CITATIONS.md. No source proves order 5 or order 4 of the Eulerian triangle, and none uses this B-spline route. But I could not read Brenti's own text, and L4 has theorem numbers only, with no page numbers.

**Access.** WebFetch failed with "host not found" on arxiv.org (abs and pdf) and on export.arxiv.org. Following the tool's guidance after two failed hosts, I stopped fetching. Everything below therefore comes from search snippets. To read the primary texts, these hosts need to be allowed:
- arxiv.org (or pdf.arxiv.org)
- samuelfhopkins.com
- sciencedirect.com
- iumj.indiana.edu
- uio.no
- ams.org

**1. Primary statement (snippets only).** Brenti, arXiv:2410.09897v1 / PSPUM 110 (2024), Conjecture 2.12:
- "the matrix A := (A(n+1,k))_{n,k∈N} is totally positive".
- "(A(n+1,k))_{0≤n,k≤44} is TP" (his finite check).
- "Conjecture 2.13 implies Conjecture 2.12 by [87, Thm. 2.8]".
- The page (proceedings p. 10) is the repository's pin; I did not re-read it.
- "Totally positive" means all minors ≥0 (Mao's definition, from a snippet).

The order-5 target is the order-5 case of this conjecture under either descent convention:
- If Brenti counts k descents from 0, his matrix is exactly E.
- If he counts from 1, his matrix is E with an extra leading zero column, which changes nothing.
- Starting the rows at n=1 only drops row 0, which is (1,0,0,...), and leaves total positivity of each order unchanged.
- The proof shows more than the target: all minors of order ≤5 are ≥0.

**Correction on the source.** The snippets do not support "Brenti 1995 JCTA 71, Conjecture 6.10". Gilmore's slides, Deb–Sokal and Deb's thesis all date the conjecture to 1996, which points to Brenti's chapter in the Kluwer volume edited by Gasca and Micchelli (1996), pp. 451–473. This is unresolved until someone reads the primary text.

**2. L4 and the other citations.** These were seen in secondary sources only, so L4 is not fully pinned.
- **Nonnegativity of the collocation matrix:** Karlin 1968, Ch. 10, Theorem 4.1 (page not found). Also de Boor 1976, IUMJ 25, 541–551 (theorem number unconfirmed), de Boor–DeVore 1985, Theorem 2, and Floater's 2022 notes, Theorem 2: for increasing points and indices the determinant is ≥0, and it is >0 iff every diagonal entry is >0.
- **Schoenberg–Whitney:** the 1953 Trans. AMS paper is about translation determinants of Pólya frequency functions. The cardinal B-spline is not such a function, so the draft's citation of it should be replaced by de Boor 1976 / Karlin Ch. 10.
- **Where the strictness citation is actually needed:** at the chosen points the collocation matrix is triangular with a positive diagonal whenever k ≤ a0−1 or n−k ≤ a0−1. So Schoenberg–Whitney is load-bearing only when k ≥ a0 and n−k ≥ a0.
- **Basic composition formula:** Karlin 1968, Ch. 1, Eq. (2.5), p. 17 (secondary citation), and Andréief 1886. The draft proves it directly, so this citation is attribution only.
- **Generalized Vandermonde:** I recommend the bialternant formula (Vandermonde times a Schur polynomial). It covers integer exponents and points at 0 with no limiting argument.
- **Eulerian/B-spline identity:** Wang–Xu–Xu, arXiv:0808.2349, Theorem 1.1, A_{d,k}=d!B_{d+1}(k). This matches L1 if A_{d,k} counts k−1 descents; I checked d=1,2 by hand, but not their centring convention. Laplace/Stanley's hypercube slice volumes are an older equivalent.
- **Karlin–Proschan 1960:** Ann. Math. Statist. 31, 721–736, p. 724 (via Nahmias–Proschan): if f is a PF_k density, its n-fold convolution is TP_k in (n,x). With f uniform this gives order 2 of the Eulerian triangle; that consequence is my own observation, not found in print.

**3. Prior art.** I ran about 60 searches. The only source on higher orders is Mao: order 3 is proved, and his Remark 1.2 explicitly says the order-4 argument is not a proof. No paper citing Mao claims order 4 or 5, and nothing treats total positivity of M_q(x) in the order q.
- **GitHub:** the only Eulerian-plus-B-spline hit is the ralfanop "Eulerian polar-curve" repository, which judging by its pull-request titles concerns log-concavity, not minors.
- **Repository notes:** none of the research/brenti-eulerian notes contains this route or an order-5 proof. order-four.md is a discrete seed/Muirhead method, and order-five.md records an obstruction to that method.
- **Internal precedent:** the same B-spline skeleton was used in this project's own size-3 monotonicity proof (v2 monotone-3). It is internal and already disclosed, so I do not count it as a priority conflict.

**Not checked:**
- MathOverflow: the domain-filtered search was refused, and unrestricted searches found nothing.
- The Zhang thesis was not located.
- The pith.science review page and the solved-conjectures Wang–Yang page were not read.
- No code search of Mathlib or formal-conjectures was done; Brenti's original source (1995 or 1996) is still unconfirmed.

**Next steps (all in CITATIONS.md):**
- Make strictness independent of Schoenberg–Whitney: show the half-integer B-spline sequence has a real-rooted generating polynomial, then use non-intersecting paths. First test: an exact Sturm root count for p ≤ 100.
- Read de Boor 1976 and Floater's notes once those hosts are allowed.
- Quote Conjecture 2.12 verbatim once arxiv.org is allowed.

