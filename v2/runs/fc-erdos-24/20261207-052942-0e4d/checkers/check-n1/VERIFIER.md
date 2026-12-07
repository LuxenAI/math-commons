# Checklist for certificate check-n1 (fc-erdos-24)

Derived from the statement and the author's one-line claim only.

Statement: every triangle-free graph on 5n vertices has at most n^5 copies of C5.
Claim (n = 1 only, illustration): over all 2^10 labelled graphs on 5 vertices,
the triangle-free ones contain at most one 5-cycle.
Data: one line, "distinct 5-cycles in K5: 12 max C5 count over triangle-free
graphs on 5 vertices: 1".

"Copy of C5" means a subgraph isomorphic to C5 (a 5-edge set forming a 5-cycle).
Counting labelled embeddings instead would give 10 per cycle, so the n = 1 bound
would fail under that reading. The checker reports that count too.

Strongest precise statement the data supports, and what is checked:

1. Parse: the file is exactly one line in the stated format, with two canonical
   non-negative integers and nothing else.
2. K5 has exactly 12 distinct 5-cycles (the data's first value). This is checked
   two independent ways: canonical vertex sequences 0,a,b,c,d with a < d, and all
   C(10,5) = 252 five-edge subsets that are 2-regular and connected. Both must give
   the same set, and the count must equal 4!/2.
3. Exactly 2^10 = 1024 labelled graphs on {0..4} are enumerated, each once.
4. Triangle-freeness is computed two ways (all 10 triples, and adjacent pairs
   sharing no common neighbour), and the two must agree on every graph.
5. The C5 subgraph count is computed four ways on every one of the 1024 graphs,
   not only the triangle-free ones: subset test against the 12 cycles of K5;
   a Hamiltonian-cycle DFS from vertex 0, halved; injective cyclic vertex
   sequences, divided by 10; and the Harary-Manvel trace formula
   (tr A^5 - 5 tr A^3 - 5 sum_i (d_i - 2)(A^3)_ii)/10 in exact Fractions.
   All four must agree.
6. The maximum C5 count over triangle-free graphs equals the data's second value.
7. That maximum is <= 1^5 = 1 (the n = 1 case of the statement) and is attained.
   Its maximisers are exactly the 12 labelled copies of C5. In a triangle-free
   graph on 5 vertices every C5 copy is induced.
8. Sanity: there are 388 labelled triangle-free graphs on 5 vertices. This is
   checked by brute force and by the recursion T(n) = sum over triangle-free H on
   n-1 vertices of #independent sets(H), and matches OEIS A006785.
9. The condition is load-bearing: without triangle-freeness the maximum is 12
   (K5), not 1.
10. Negative controls: corrupted copies of the data must be rejected, including
    every single-digit substitution, swapped values, a missing field, an extra
    line, empty input, non-canonical integers and changed labels. The
    original must be accepted by the same code path.

This covers n = 1 only. It says nothing about general n.
