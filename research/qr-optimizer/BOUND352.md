# A lower bound with a constant 472-bit term

Use the clean reversible grammar, narrow count widths and exact payload
contract in README.md. Write X for the base optimum and Y for the
expanded optimum at those widths. Require a base spelling.

**For 267 ≤ X ≤ 940, the expanded price satisfies**

    Y ≥ ceil((X + 472)/4).

The constant cannot be increased. Equality holds, for example, at
X=928 and Y=350. The proof below gives additional exact, discrete
constraints. The results concern single-symbol QR Model 2. They do
not require identical character boundaries in the two encodings.

## Discrete statement

For integer t between 273 and 352 and Y ≤ t, the following maxima are
both sharp. They complete the [previous tables](BOUND272.md) to give
an exact saving limit at **335 ceilings** from 18 through 352.

| Ceiling t | Maximum X | Maximum X−Y | Y attaining both |
|---|---:|---:|---:|
| 273–277 | 608 | 335 | 273 |
| 278–280 | 616 | 338 | 278 |
| 281–285 | 640 | 359 | 281 |
| 286–293 | 672 | 386 | 286 |
| 294–301 | 704 | 410 | 294 |
| 302–309 | 736 | 434 | 302 |
| 310–317 | 768 | 458 | 310 |
| 318–325 | 800 | 482 | 318 |
| 326–333 | 832 | 506 | 326 |
| 334–341 | 864 | 530 | 334 |
| 342–349 | 896 | 554 | 342 |
| 350–352 | 928 | 578 | 350 |

At M, the last row takes a constructed input from version 7 to version 3.
It saves **58.47%** of grid area. Text and bytes are both prescribed.

```python
text = 'ط·”ĊĦ±Х§е§х§ѕ§О§Ю§о§ю§ўББССџ№'
raw = bytes.fromhex('d8b7a1a4a1b1c5a1b1d5a7e5a7f5a7bea7cea7dea7eea7fea7a2c1c1d1d19fb9')
```

## Proof

The copying argument and the implicit exclusion through 352 in ONSET.md
handle all plans without a declared incompatible dot. The search in
BOUND272.md covers both orientations of every positive interval around
a declared incompatible dot. The reduction using the monotone score
f=4p−u applies unchanged. For each new ceiling, 4t minus the proposed
maximum X is at most 504, and 3t minus the proposed maximum saving is
also at most 504. Therefore a violation requires f ≤ 503.

The larger run uses three extra lower bounds. They only reject states
incapable of contributing a counterexample.

1. Compute minimum remaining prices in reverse. If a step enters q
   and leaves r, then q+y=x+r. Given r, a predecessor is recovered by
   removing suffix y from x+r and keeping the nonempty remainder.
   Both terminal types, alignment and crossing, are seeded. Include
   free ASCII rotations and periodic UTF-8 identities. Index estimates
   by the first assignment and mode of the suffix, omitting their
   opening charge. A query adds that opening from its actual current
   label. Backward extension cannot decrease cost. With a fixed entry
   label the same property follows from the triangle inequality for
   declarations and headers. Checking all dot-ending queues this way
   gives necessary tail costs 80 forward and 96 reverse. At a remaining
   budget of at most 64 the entire cost lookup can be used. It grants
   all base choices independently.
2. In reverse order, a free Latin-1 prefix could in principle follow
   the last G group. Its sole terminal needs queue byte 83 in hex.
   Neither G nor a clean implicit Latin-1 unit ends in that byte, and
   ASCII cannot supply it. The residual immediately after the dot ends
   in its full pair. Thus some later declared non-G assignment must
   occur in either orientation. Before visiting the dot, at least 96
   additional units of f must be reserved for this change in addition
   to the dot and its possible opening.
3. When no assignment change is affordable on a singleton page, an
   exact optimistic same-page search suffices for queues of length at
   most three. Such pages have one byte per expanded unit. Forward
   queue length cannot increase. Therefore a reverse search clipped to
   three bytes misses no path from these queues.

The reference run at 272 bits and the accelerated calculation agree on
all 22 terminal summaries. At 352 and score limit 503 there are 320,465
forward states and 498,719 reverse states. All 27 terminal summaries
are forward and both ends are aligned Byte mode. The smallest score
is **472**. The extension calculation from BOUND272.md now allows up
to 170 additional bits. The 39 cases needing a sharper charge again
consist of singletons with less than eight bits spare. They can all
be copied on the final assignment in one run. This proves the table's
upper direction. The witnesses in frontier_m.py prove attainability.

For the affine inequality, when Y ≤ 352 all incompatible declarations
have 4Y−X ≥ 472 by the minimum terminal score or by earlier pruning.
For a copyable plan with X ≥ 267, direct enumeration of the alternating
groups verifies 4Y−X ≥ 472 as well. For Y ≥ 353 and X ≤ 940 the inequality
is immediate. The last nine witness rows have 4Y−X = 472 exactly.

## Reproduce

Run the setup and earlier proofs in README.md, including the wide implicit
check. Then run `python3 frontier_m.py` and `python3 bound352.py`.
The first lists the witnesses. The second generates and checks the
reverse bounds, compiles the sweep, checks the complete table and writes
both PNGs for every row under `out/352`. The projection in PROJECTION.md
also checks each expanded price under a wider reader contract. Its
fixed-input statement is separate from the comparison between grammars.
