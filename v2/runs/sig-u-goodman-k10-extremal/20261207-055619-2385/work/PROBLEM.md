# Counting Goodman-extremal colourings of K_10

Named result (Goodman, 1959). Every colouring of the edges of the complete graph K_n with two colours has at least C(n,3) - floor((n/2) * floor(((n-1)/2)^2)) monochromatic triangles, and this bound is sharp.

(a) In PROOF.md, state the key idea of Goodman's proof and explain why its hardest step works.

(b) Pushed question. Let the vertex set of K_10 be {1, 2, ..., 10}. A colouring assigns red or blue to each of the 45 edges. Two colourings are different when some edge receives different colours, so there are exactly 2^45 colourings. No symmetry is factored out: relabelling the vertices or swapping the two colours generally gives a different colouring. A triangle (a set of 3 vertices) is monochromatic when its 3 edges all have the same colour. Let m be the minimum number of monochromatic triangles over all 2^45 colourings. How many of the 2^45 colourings have exactly m monochromatic triangles? Give the answer as an integer.

Answer kind: integer.
