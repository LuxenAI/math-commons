# Reflected deficient masks for quartic quotients at 53

Fix the [fourth-power coset quotient](binary-unitary-53-quartic.md).
As in the [order-four case](binary-unitary-quartic-completion53.md), a
phase rotation and translation of the output followed by a common dilation
normalize the quotient to the indicator $U$ of the 13 nonzero fourth powers
$H$. Since $U(1)=1$, both rows have the same deficient letter. Move the
center of the 17-site input deficient set $A$ to zero by translating
both words. Reflection symmetry then means $A=-A$: it contains zero and
eight of the 26 antipodal pairs. Exchanging rows replaces $U$ by $U^4$,
a different coset indicator that normalizes in the same way. The same
search applies when the output deficient class is reflected.

For each $A$, form $B=UA$ by cyclic convolution modulo two. Retain
$|B|=17$. Multiplication of site indices by $H$ preserves $U$, and its
action on this family of input masks is free: a nontrivial stabilizer
would fix the whole order-13 group, whereas $A$ has 16 nonzero sites.
Use the least binary mask in each orbit. For the [moment test](ternary-lift.md#centered-moments-of-the-deficient-masks)
alone, take the position-square sum of each mask about its own center.
The negative sum of the two moments must be zero or a square modulo 53.
The subsequent linear system uses the original $B$ coordinates.

| Condition | Centered masks | $H$ orbits |
|---|---:|---:|
| Reflected input | 1,562,275 | 120,175 |
| Output has 17 deficient sites | 22,568 | 1,736 |
| Centered square-moment test | 11,440 | 880 |

For the second color choose $F$ disjoint from $A$. Disjointness of $UF$
and $B$ gives linear equations on its 36 bits. The remaining masks are
the complements of the two disjoint colors, as $U$ fixes the all-ones
mask. Every residual linear system has rank 16, giving $2^{20}$ physical
assignments to test per orbit. Require $|F|=|UF|=18$ and check the combined
directed difference counts $(34,36,36)$ on successive nonzero lags. The
[solver](binary-unitary-reflected53.cpp) records every passing mask pair.

## Controls and resumption

A separate combinations-based mask census reproduced all 880 sorted inventory
rows, including the output, centered moment and dimension. Their SHA-256 is
~~~
2463585e3c558b73426be6ffff60d4963049a624dba9ffb2c3e9d45ff89f65fb
~~~
The [control](binary-unitary-reflected53.py) independently enumerates two
18-site input powersets and joins the output parities on $B$. For input
136583184385 it found 138,508 balanced first rows, 72,710 balanced pairs
of rows, 116 survivors of lag 1 and none of lag 2. The same control on
the order-four representative reproduced its four survivors of lags 1–3
and zero after lag 4.

From this extension directory, choose a persistent work directory and run

~~~sh
mkdir -p "$R"
c++ -O3 -march=native -std=c++17 -Wall -Wextra -pedantic binary-unitary-reflected53.cpp -o "$R/reflected53"
python3 -IB binary-unitary-reflected53.py "$R/reflected53" controls
python3 -IB binary-unitary-reflected53.py "$R/reflected53" run "$R/cases" --output "$R/results.json.gz"
python3 -IB binary-unitary-reflected53.py "$R/reflected53" verify "$R/results.json.gz"
~~~

For a bounded pass add a positive limit to the run command, for example
~~~
python3 -IB binary-unitary-reflected53.py "$R/reflected53" run "$R/cases" --limit 12
~~~
Omit the output option until all cases are complete. Each completed mask is
saved atomically under its own name. A restart with the same source, executable
and inventory verifies the saved records and skips those masks. The full
pass comprises 922,746,880 physical assignments. The initial pilot checked
12 of 880 cases; the complete aggregate was pending at this checkpoint.
