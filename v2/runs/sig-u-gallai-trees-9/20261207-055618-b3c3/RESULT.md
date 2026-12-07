# Counting the exceptions to degree-choosability (list Brooks)

**Label: verified** · problem `sig-u-gallai-trees-9` (benchmark) · run `20261207-055618-b3c3`

Label notes:
- review came from the same runtime (allowed by policy for this label)
- 1 of 7 claims are cited, not proved here

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

All graphs are finite and simple. For a graph G, a list assignment gives each vertex v a finite set L(v) of positive integers. An L-colouring is a map c with c(v) ∈ L(v) for every vertex v and c(u) ≠ c(v) for every edge uv. G is degree-choosable if G has an L-colouring for every list assignment with |L(v)| ≥ deg_G(v) for all vertices v.
(a) In PROOF.md, state the key idea of the proof of Brooks' theorem in its list form, the Borodin / Erdős–Rubin–Taylor characterisation of degree-choosable graphs, and explain why its hardest step works.
(b) Count the connected graphs G with vertex set {1, 2, …, 9} that are not degree-choosable. Graphs are labelled: two graphs on {1, …, 9} are different whenever their edge sets differ, even if they are isomorphic. Give the answer as an integer.

Source: https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/ (MIT (math-commons v2)). Statement sha256 c885e4319f82.

## Answer

Submitted: `54220780` (integer). Matches the sealed answer.

By the Borodin / Erdős–Rubin–Taylor theorem, a connected graph fails to be degree-choosable exactly when it is a Gallai tree (every block is a complete graph or an odd cycle); PROOF.md proves both directions. Counting labelled connected Gallai trees with the block-decomposition generating function R = x·exp(B′(R)), in exact rational arithmetic, gives 54,220,780 for n=9. A brute force over every graph confirms the counts for n≤8, and a search that tests degree-choosability directly confirms them for n≤5.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Certificate gallai-counts | pass | checker by `claude:manual:wf-cert-check-1`, same-runtime |
| Independent review | pass | by `claude:manual:wf-review-2` (same-runtime), bound to 76607096ecd4 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 284,446 | 2,500,000 |
| 2 | cert-check | manual | ok | n/a | 400,000 |
| 3 | review | manual | ok | n/a | 800,000 |

Total: 284,446 tokens (runtime-reported; zero-token stages are deterministic; 2 manual step(s) report no usage, so this undercounts).

## Review defects

- **major** (PROOF.md §C5 and Claims row C5; ANSWER.json claim C5) D1. The cited sources for R = x·exp(B′(R)) (Harary & Palmer, Graphical Enumeration, Ch. 1; Bergeron–Labelle–Leroux, Combinatorial Species and Tree-like Structures, §4.2) could not be confirmed in this environment. There is no web tool, and the proxy refused the hosts tried. Under the review rules an unconfirmed citation is at least major. It is not blocking, because the result does not rest on it: §C5 gives the bijective reason, the referee re-derived the identity (a rooted structure is the root plus a set of B′-structures with an R-structure substituted at each non-root vertex; the block class is closed under relabelling), and an exhaustive enumeration of all labelled Gallai forests on 9 vertices that does not use C5 gives the same 54,220,780. Repair: write the decomposition bijection out as a proved claim and pin the citations to exact equation or theorem numbers.
- **minor** (PROOF.md §C4 first bullet; §(a) 'Unequal lists') D2. 'take α ∈ L(u) \ L(v)' assumes this set is non-empty, but L(u) ≠ L(v) only guarantees that one of L(u)\L(v) and L(v)\L(u) is non-empty. The degrees can differ, so L(u) ⊊ L(v) is possible. Repair: add 'swapping u and v if necessary'.
- **minor** (PROOF.md Claims table row C3) D3. The table states Brooks' theorem in full (any connected graph that is neither complete nor an odd cycle is Δ-colourable), but §C3 proves only the 2-connected d-regular case, which is all C4 needs. Repair: restate C3 as the special case that is proved.
- **minor** (PROOF.md Claims C6/C7, §C6, §C7; ANSWER.json C6/C7 evidence) D4. The evidence files cited (scripts/egf.py, scripts/brute.c, scripts/direct.py, cert/gallai_counts.json) are not in the review copy, so the referee could not re-run or inspect them. Taken alone they are supported only by the harness receipt. The referee's own independent recomputation confirms every computed value. Repair: ship the scripts and certificate with the reviewed files.
- **minor** (PROOF.md §(a) theorem attribution) D5. 'Borodin 1979' could not be confirmed online. Borodin's characterisation is commonly dated 1977 (conference abstract), with his 1979 thesis also cited. This is attribution only; the theorem is proved within the write-up (C1, C4), so nothing depends on it. Repair: give the full Borodin reference.

## Proof (as submitted)

### Non-degree-choosable connected graphs on {1,…,9}

**Result.** A connected graph is not degree-choosable exactly when it is a Gallai tree (every block is a complete graph or an odd cycle). There are **54 220 780** labelled connected Gallai trees on {1,…,9}, so that is the answer to (b).

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | A connected Gallai tree is not degree-choosable. | proved | §C1 |
| C2 | Greedy lemma: if G is connected, \|L(v)\| ≥ deg(v) for all v, and \|L(v₀)\| > deg(v₀) for some v₀, then G is L-colourable. The same argument shows that if a connected induced subgraph H of a connected G is degree-choosable, then G is too. | proved | §C2 |
| C3 | Brooks' theorem: a connected graph that is not complete and not an odd cycle is Δ-colourable. Here it is only needed for 2-connected d-regular graphs. | proved (sketch of the standard proof) | §C3 |
| C4 | A connected graph that is not a Gallai tree is degree-choosable. | proved from C2 and C3 | §C4 |
| C5 | The rooted labelled counts satisfy R(x) = x·exp(B′(R(x))), where B is the EGF of the allowed blocks. | cited (standard block decomposition) | §C5 |
| C6 | The number of labelled connected Gallai trees on n vertices for n = 1..9 is 1, 1, 4, 29, 323, 4807, 90185, 2041881, 54220780. | computed | `scripts/egf.py` (exact rationals), `cert/gallai_counts.json`. For n ≤ 8 it also matches an independent brute force over all 2^C(n,2) graphs (`scripts/brute.c`). |
| C7 | Direct check of the characterisation: for n ≤ 5, exhaustive search over list assignments gives 1, 1, 4, 29, 323 non-degree-choosable connected labelled graphs, matching C6. | computed | `scripts/direct.py` |

C1 and C4 together give the characterisation (C5 and C6 then give the count).

## (a) The list form of Brooks' theorem: key idea

**Theorem (Borodin 1979; Erdős, Rubin, Taylor, "Choosability in graphs", Congr. Numer. 26, 1979).** A connected graph G is not degree-choosable if and only if every block of G is a complete graph or an odd cycle (G is a "Gallai tree").

**Key idea.** Colour greedily towards a vertex that has slack. Order the vertices by decreasing distance from a chosen root. Every non-root vertex then still has an uncoloured neighbour when it is coloured, so a list of size deg(v) always leaves a free colour. Only the root can get stuck. The proof therefore has to create slack at the root, in one of two ways:

- **Unequal lists.** An edge uv may have L(u) ≠ L(v). Colour u with a colour α ∈ L(u) \ L(v) and delete u. Then v has more colours than neighbours in G − u, so v can serve as the root.
- **Equal lists.** If all lists in a 2-connected block are equal, the problem is ordinary d-colouring of a d-regular graph. Here Brooks' trick applies: give two non-adjacent neighbours x, y of a vertex v the same colour. Then v sees at most d − 1 distinct colours.

**Why the hardest step works.** The hardest step is to find x, y, v with xv, yv ∈ E, xy ∉ E and G − {x, y} connected (Lovász's lemma; see §C3). It works because of 2-connectivity. If G is 3-connected, any induced path x–v–y will do; one exists because G is connected and not complete. If G has a 2-cut, choose v so that G − v has a cut vertex. Then G − v has at least two leaf blocks. Because G is 2-connected, v has a neighbour in the interior of each leaf block; take x and y in two different leaf blocks. They are non-adjacent. Deleting interior vertices of leaf blocks does not disconnect G − v, and v keeps a neighbour because d ≥ 3. So G − {x, y} is connected.

## §C1 Gallai trees are not degree-choosable

The proof is by induction on the number of blocks. We build a list assignment L with |L(v)| = deg(v) and no L-colouring.

- K_n: give every vertex the list {1,…,n−1}. There is no proper colouring.
- Odd cycle: give every vertex the list {1,2}. There is no proper colouring.
- K_1: the list is empty, so there is no colouring.

For the inductive step, let B be a leaf block attached at the cut vertex v, and let G′ = G − (B − v). By induction there is a bad assignment L′ for G′, and there is a bad assignment L_B for B. Rename colours so that L_B uses colours that do not appear in L′. Set:
- L(v) = L′(v) ∪ L_B(v), which has size deg_{G′}(v) + deg_B(v) = deg_G(v);
- L(w) = L′(w) on G′ − v;
- L(w) = L_B(w) on B − v.

Suppose c were an L-colouring. If c(v) ∈ L′(v), then c restricted to G′ is an L′-colouring, which is impossible. Otherwise c(v) ∈ L_B(v), and c restricted to B is an L_B-colouring, which is also impossible. ∎

## §C2 Greedy lemma

Let G be connected and let r be a root. Colour the vertices in order of non-increasing distance from r. Each vertex w ≠ r has a neighbour on a shortest path to r, and that neighbour is coloured later. So at most deg(w) − 1 colours are blocked at w, and |L(w)| ≥ deg(w) leaves a free colour. Finally r has at most deg(r) coloured neighbours, which is fewer than |L(r)| if r has slack.

**Subgraph version.** Let H be a connected, degree-choosable induced subgraph of G. First colour G − V(H) greedily in order of non-increasing distance from H; each such vertex has a later-coloured neighbour, so it always has a free colour. Then, for w ∈ H, delete from L(w) the colours of w's neighbours outside H. At least deg_G(w) − (deg_G(w) − deg_H(w)) = deg_H(w) colours remain, and H is degree-choosable, so H can be coloured. ∎

## §C3 Brooks' theorem for 2-connected d-regular graphs that are neither complete nor odd cycles

- **d = 2.** G is an even cycle, which is 2-colourable.
- **d ≥ 3.** Choose v, x, y as in (a). Give x and y colour 1. Then colour G − {x, y} greedily in order of non-increasing distance from v; this graph is connected, so every vertex before v has an uncoloured neighbour. When v is reached, two of its neighbours share a colour, so at most d − 1 colours are blocked and a free colour remains.

The existence of v, x, y is shown in (a). ∎

## §C4 Non-Gallai connected graphs are degree-choosable

Since G is not a Gallai tree, some block B is neither complete nor an odd cycle. Such a block has at least 4 vertices, so it is 2-connected. Blocks are induced subgraphs. By C2 it is enough to show that B is degree-choosable.

Take lists with |L(w)| ≥ deg_B(w). We may assume equality, because shrinking lists only makes colouring harder.
- If some edge uv has L(u) ≠ L(v), take α ∈ L(u) \ L(v) and colour u with α. Remove α from the lists of u's neighbours. B − u is connected, every vertex still satisfies |L| ≥ deg, and v has slack. C2 finishes the colouring.
- Otherwise B is connected and all lists equal the same set S with |S| = deg(w) for every w. So B is |S|-regular, and C3 gives a colouring from S. ∎

## §C5 Counting by blocks

Every connected graph is built from its blocks arranged in a block-cut tree. For labelled connected graphs whose blocks lie in a class 𝓑, the rooted EGF R(x) = Σ r_n xⁿ/n! (where r_n = n·c_n) satisfies

R(x) = x · exp(B′(R(x))).

Reason: at the root, there is a set of blocks containing the root. Each other vertex of such a block carries its own rooted structure. Sources: Harary & Palmer, *Graphical Enumeration* (1973), Ch. 1 (blocks); Bergeron, Labelle & Leroux, *Combinatorial Species and Tree-like Structures* (1998), §4.2.

The allowed blocks are K₂, K_n for n ≥ 3, and odd cycles C_n for n ≥ 5 (C₃ = K₃ is already counted). This gives b_n = 1 + [n odd, n ≥ 5]·(n−1)!/2. So b = 1, 1, 1, 13, 1, 361, 1, 20161 for n = 2..9.

## §C6 Computation

`scripts/egf.py` solves the functional equation with exact `Fraction` arithmetic by fixed-point iteration, which is exact to order 12. It gives c_9 = 54 220 780.

**Independent check.** `scripts/brute.c` enumerates every graph on n ≤ 8 labelled vertices. It finds the blocks with Tarjan's algorithm and accepts a connected graph when every block is complete or is an odd cycle (a 2-connected block with as many edges as vertices). It reproduces c_1..c_8 exactly. Its connected-graph totals, 1, 1, 4, 38, 728, 26704, 1866256, 251548592, are the known numbers of labelled connected graphs.

Sanity check for n = 4: there are 16 trees, plus K₄, plus 12 graphs made of a triangle with a pendant edge, giving 29.

**Certificate** `cert/gallai_counts.json` contains the keys:
- `block_counts_b`: b_n for n = 2..9;
- `rooted_counts_r`: r_n;
- `connected_counts_c`: c_n;
- `relation`: the functional equation;
- `bruteforce_c_n_le_8`: the brute-force counts.

A checker should verify r_n = n·c_n and that the r_n satisfy R = x·exp(B′(R)) up to x⁹.

## §C7 Direct check of the characterisation

`scripts/direct.py` decides degree-choosability without using the theorem. For each isomorphism class of connected graph it enumerates every list assignment with |L(v)| = deg(v), introducing new colours in canonical order. This is complete up to renaming colours. It then backtracks for a colouring. For n = 1..5 it finds 1, 1, 4, 29, 323 non-degree-choosable labelled graphs, which matches C6 (n = 5 takes about 7 minutes).

