# Non-degree-choosable connected graphs on {1,…,9}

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
