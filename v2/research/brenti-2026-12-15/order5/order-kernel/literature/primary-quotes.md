# Primary-source quotations

The PDFs were retrieved on 2026-12-15 from arXiv's public bulk-data mirror on Google Cloud Storage (bucket `arxiv-dataset`, https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/...). That host is on this environment's allowlist; arxiv.org is not. Text was extracted with pdftotext. The PDFs are not committed. Only short quotations are given here.

| file | sha256 |
|---|---|
| 2410.09897v1.pdf (Brenti) | b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b |
| 2608.29224v1.pdf (Mao) | 737c884ecdde26c39d18d974a2904a6c68bd36ca273b4065590f056cf2e62e2f |

## Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1, §2 (printed page 10)

Definition of TP (p. 9 of the PDF text): "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have nonnegative determinant."

Setup and conjecture: "For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of permutations in S_n that have k descents). The following conjecture was first put forward in [25, Conj. 6.10].

Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.

It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP."

Reference [25]: "F. Brenti, Combinatorics and total positivity, J. Combin. Theory Ser. A, 71 (1995), 175–218."

Consequence for this work: with descents counted from 0 and N = {0,1,2,...}, Brenti's matrix is exactly E(n,k) = A(n+1,k) as used here, with E(n,k) = 0 for k > n. No index shift. The order-5 claim is the order-5 case of Conjecture 2.12. The conjecture originates in the 1995 JCTA paper, Conjecture 6.10, not the 1996 Kluwer chapter.

Conjecture 2.13, quoted for context (the monotone conjecture): "For all i, j, r ∈ N the determinant of the submatrix determined by the rows indexed by i, i+1, ..., i+r and columns indexed by j, j+1, ..., j+r is a monotonically increasing function of i ∈ N."

## Mao, *Eulerian triangle is totally positive of order 3*, arXiv:2608.29224v1

Theorem 1.1: "The Eulerian triangle is totally positive of order 3. Moreover, every admissible minor of order at most 3 is strictly positive."

Remark 1.2: "Applying this method, we obtained, with the assistance of GPT-5.6 Sol and Rethlas, a computer-assisted argument suggesting that the Eulerian triangle is TP4. The argument reduces the verification to the computation of 126 minors of order 4, all of which pass symbolic checks. However, because the AI-generated argument has not been independently verified by hand, we do not regard it as a proof of TP4."

Theorem 2.5 (the consecutive-minor criterion; it is the same statement as claim C3 used here): "Let M = [M(n, k)]_{0≤k≤n≤N} be a finite lower triangular matrix, and let r ≥ 1 be fixed. Suppose that every admissible minor with consecutive s rows and consecutive s columns is strictly positive for 1 ≤ s ≤ r. Then every admissible minor of M of order at most r is strictly positive. In particular, M is TP_r." Mao notes after the proof that it applies to infinite lower triangular matrices through finite truncations.
