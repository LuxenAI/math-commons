# A Kanji cap at the first count-width change

Use the [paired-reader rules](README.md) and the fixed scalar factorization of an optimal middle-width base plan
with at least one declaration and no ASCII. Let X,Z be the two global
base minima. Write x≤X, N for byte length, R for the minimum Byte run
count and U,K for the counts of eligible native words and eligible Kanji
words, respectively. Set G=8N+24R. A factorization need not minimize
both widths.

Set I=1 if some proper nonempty initial Latin-1 span passes the
implicit Byte agreement test and the remaining suffix needs R−1 runs.
Otherwise use I=0. The agreement applies to that span alone. For a
plan with later declarations the aggregate guess condition is absent.

Let P=floor((G−x)/3)−4I and M=min(K,P). Then P≥0 and

    Z ≥ G+8R−12I−5(U−K)−9M.

Writing J_K,J_H for the number of adjacent eligible pairs of the
respective native modes gives the stronger lower bound

    Z ≥ G+8R−12I−5(U−K)+2J_H−3M−6min(M,K−J_K).

For example if one only knows that Z≤z, put A=G+8R−z−12I−5U.
The first inequality is equivalent to the necessary restrictions

    ceil(A/4) ≤ K ≤ floor((9P−A)/5).

When I is unknown, I=0 is compulsory if G−x<12. Otherwise take
the weaker bound over the two alternatives. The upper bound on K
always remains valid with I replaced by zero.

## Proof by forced assignments

Every non-ASCII word compatible with 20 or 29 is exclusive to that
assignment. This is checked for all 6,935 and 7,443 such words by
`native_prices.py`. Group them into maximal blocks on one page. These
blocks each consume exactly one mandatory run in a minimum partition,
and neither neighbor can share that assignment. The other portions
allow only Byte and can be cut greedily at both widths.

In an explicit plan any initial implicit Byte words are Latin-1.
There is no saving unless one such segment and the remaining declared
runs use exactly R runs altogether. In all other cases the extra
segment header costs at least as much as the saved 12-bit declaration.
With R runs, one initially undeclared contiguous run is exactly the
case I=1, and it saves 12. No forced native block can intersect that
prefix. A new cut cannot expose U+FEFF. Feasibility requires
a preceding UTF-8 word. In the absence of ASCII it shares the
exclusive page 26, verified on the catalogue. Unlisted scalars
have only that page. Count widths use the relaxed-price convention.

Within a forced block, group adjacent eligible cells into maximal
clusters. Using any cell in native mode forces the entire cluster
to be native at an optimum. Extending the native segment into its
eligible neighbor saves at least three data bits without increasing
the header cost. Each cluster acts independently. Ineligible cells
separate clusters and remain Byte. With B the Byte header and H the
relevant native header, the saving of an n-cell cluster relative to
an all-Byte block is

    max(0,3n−H−jB),

where j=−1 for a pure block, j=0 when a mixed cluster touches one
endpoint and j=1 for an internal cluster. These exact savings
subtracted from 8N+(B+12)R−12I give both fixed-factorization explicit
minima. At the middle width this is Z. At narrow widths it is at
least X.

Each narrow Kanji saving is a multiple of three (B=H=12). Write S
for their sum. As the other narrow savings are nonnegative,
S≤G−x−12I, hence S≤3M. Let F count pure page-20 blocks. Each costs
at least three units of S, and F≤K−J_K. On moving to middle widths
a pure block gains six more bits of saving. In a mixed block the
saving cannot increase. Thus the middle Kanji saving is at most
3M+6min(M,K−J_K). The middle Hanzi saving is at most 3(U−K)
plus two per pure page-29 block, or at most 5(U−K)−2J_H. This proves
both inequalities.

A separate width bound follows immediately. Let F_H1,F_H2 count
pure page-29 blocks of length one, or at least two. Neither mixed
saving increases. A pure Hanzi block gains five bits of saving for
one cell or six for at least two. Therefore

    Z−X ≥ 8R−6F−5F_H1−6F_H2.

The requirement that a middle optimizer uses a declaration matters.
For 駅我 with bytes 8977ced2 the all-implicit optima are X=54,Z=58.
The displayed width inequality would incorrectly require Z≥59.

## Checks

Run `python3 native_prices.py` in the [replay environment](README.md).
Each sample of the nine-letter alphabet ends with a page-24 letter
to force declarations. The script checks 7,381 short sequences against both shortest
paths, plus 192 long cluster examples and 450 sharp examples at all
three rounding residues. To attain the first bound for 0≤M≤K and
any H=U−K, concatenate an optional Latin-1 Á, then ط, then M copies
of 駅ط, H copies of 我ط and, if K>M, K−M copies of ｱ駅 followed by ط.
Use page 20 for 駅 and ｱ, page 29 for 我 and page 24 for ط. The mixed
block has zero saving. The script checks the available factorization
is unique, G−X=3M+12I, and the formula is exact at x=X,X−1,X−2 for
K=0..8 and H=0..4.

The count bound is exact on 6,491 of the 7,381 short examples.
Using the adjacency counts raises that number to 6,897. For
`駅ｱ駅ط` with bytes `8977b18977d8`, the original per-cell estimate
gives only 94. The two Kanji cells are part of a mixed block with
no narrow saving. The new bound predicts all 112 bits. The solver
reports X = 96 and Z = 112.

The same replay verifies four physical version-11 inputs. At each
level take x=cap9+1, z=cap10, G=x+7, R=(z+24−G)/8, N=(G−24R)/8.
Encode N−R−5 copies of ط, followed by ط駅ط駅ط我طｱ駅ط and the first
R−9 letters of alternating אط (page 10 for א). Now U=4, K=3, M=2,
I=0, and the new floor is exactly z+1 versus z−8 without the K cap.
Both reader replays give version 11 for both grammars. The prices
at H,Q,M,L are 977,1233,1729,2193 bits respectively.


## The actual version 10 comparisons

The [current four witnesses](VER10.md) each have a unique base
factorization. The width inequality using pure blocks is exact
on all four. These are observed equalities on individual inputs.

| Level | X | Z | Kanji cap on Z, as a lower bound | Required increase |
|---|---:|---:|---:|---:|
| L | 1,859 | 2,187 | 2,185 | 328 |
| M | 1,459 | 1,727 | 1,725 | 268 |
| Q | 1,058 | 1,231 | 1,225 | 173 |
| H | 805 | 973 | 973 | 168 |

At H the [350-bit input](VER10.md) has N = 32, R = 23, U = 3,
K = 1, G = 808. With x = 801, the possible initial credit is zero
and M = 1. The bound is 808 + 184 − 10 − 9 = 973. The [347-bit
near miss](EXPANDED_PRICES.md) instead has N = 33, R = 23, U = 2,
K = 0, G = 816. Even allowing a 12-bit prefix credit would require
978, above the 976-bit limit. Its actual credit is zero, giving 990.

These derivations concern the specified encoder and decoder contract.
The [implementation survey](PRIOR.md) gives context for the question.
Historical priority remains unverified.
