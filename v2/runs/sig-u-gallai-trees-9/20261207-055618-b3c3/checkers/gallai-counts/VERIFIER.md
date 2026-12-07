# Checklist for certificate `gallai-counts` (sig-u-gallai-trees-9)

Derived from the problem statement and the claim, not from the author's generator.

The claim is just "C6", which is vague. The checker tests the strongest precise statement the data format supports:

> For every n = 1..9 the number c_n of connected graphs on {1..n} that are not degree-choosable
> equals `connected_counts_c[n]`. In particular the answer to (b) is c_9 = `answer_n9` = 54220780.
> The supporting data (`block_counts_b`, `rooted_counts_r`, the stated relation and
> `bruteforce_c_n_le_8`) is exactly correct.

Assumed theorem (named in the statement, part (a)): Borodin / Erdos-Rubin-Taylor. A connected graph is
not degree-choosable if and only if every block is a complete graph or an odd cycle (a Gallai tree).
The checker tests this theorem directly from the definitions on small cases (items 4 and 5).

Checks (exact integers and `fractions.Fraction` only):

1. **Format.** Every value is an integer (floats are rejected while parsing). The key sets are exactly
   b: 2..9, r: 1..9, c: 1..9 and bruteforce: 1..8.
2. **Block counts b_n from first principles.** For n = 2..9, the checker counts the distinct edge sets
   on [n] that are K_n, or, for odd n >= 3, a Hamiltonian cycle. It enumerates every cyclic ordering
   and removes duplicate edge sets. The counts must equal `block_counts_b`.
3. **Brute-force Gallai count, n <= 7.** The checker enumerates all 2^C(n,2) labelled graphs, finds
   the blocks with Tarjan's algorithm, and counts the connected graphs whose blocks are all complete or
   odd cycles. Each count must equal c_n. The single-block graphs found this way must also give b_n
   for n <= 7.
4. **Degree-choosability from the definition, n <= 4.** For every labelled graph, the checker
   enumerates every list assignment with |L(v)| = deg(v), up to renaming colours, and tries every
   colouring. The set of connected graphs that are not degree-choosable must equal the set of Gallai
   trees from item 3, graph by graph.
5. **Gallai tree implies not degree-choosable, n <= 7.** For every labelled Gallai tree, the checker
   builds the block-palette list assignment, confirms |L(v)| = deg(v), and shows by exhaustive search
   that no L-colouring exists.
6. **Independent recursion for n <= 9.** The checker counts root branches with an integer
   recurrence, using its own b_n. The results must equal `connected_counts_c` for every n = 1..9, and
   c_9 must equal `answer_n9`.
7. **Stated EGF relation.** With R = sum r_n x^n/n! taken from the data, the checker requires
   R = x exp(Bp(R)) mod x^10 exactly, using the data's b_n. Because the coefficients are determined
   recursively, this makes the data's r_n the unique solution. It also checks r_n = n c_n.
8. **Bruteforce field.** `bruteforce_c_n_le_8[n]` must equal c_n for n <= 8.
9. **Negative control.** Several corrupted copies of the data (answer, c_9, b_5, r_7, bruteforce[8])
   must each fail at least one check.

If all checks pass, the checker prints `VERIFIED` and a final JSON line with ok = true, and exits 0.
