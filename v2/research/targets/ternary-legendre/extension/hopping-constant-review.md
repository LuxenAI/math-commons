**Pass.** No ternary word has constant agreement six at period 17 or eighteen at period 53. The census with unrestricted agreement has two nonconstant classes at 17 and three at 53 under affine position changes and color permutations. This same-owner check covers [the search](hopping_constant.cpp) at SHA-256 `81822780a11b12b23722ab5bbc7963c35012faca01bba6080062c7f8f350dcdd`. The earlier target-only source at `10050013c4726bde80b7532824db7723462149a059ffc2e25b04fe3aeaab096a` returned the same target counts.

## Reduction and orbit coverage

For multiplicities $k_i$ and constant agreement $h$ at the $n-1$ nonzero shifts, the ordered-pair count is $\sum_i k_i(k_i-1)=(n-1)h$. Trying the three sorted integers gives only $(4,4,9)$ and $(12,19,22)$ for the respective targets. For general $h$, translate the three colors in $\mathbb F_3$ to make their sum zero, uniquely since $3\nmid n$. At the two targets the zero class then has size 9 or 12 respectively.

Write $x=\sum x_j Z^j$ and use $Z^n=1$. The squared digit difference modulo 3 indicates disagreement, giving
$$
 n-h=2\left(\sum_j x_j^2-\sum_jx_jx_{j+s}\right)\pmod3
$$
for every $s\ne0$. The primitive projection of $x\bar x$ therefore equals $2(n-h)\bmod3$. The order of 3 modulo $n$ is $n-1$, so that projection lies in $\mathbb F_{3^{n-1}}$, and reversal is its unique involution. Augmentation and primitive projection determine all coefficients. A zero norm implies the normalized word is zero, accounting for the monochrome words. The other two possible norms give the two seed cosets.

Let $m=(n-1)/2$, $J=1+\cdots+Z^{n-1}$ and $e=1+J$. The word $e$ has augmentation zero and primitive value one. The quadratic-character word $\chi$ has augmentation zero and $\chi\bar\chi=-e$. The checker verifies this last equality coefficientwise at 53. Each nonzero seed coset is parametrized by the cyclic norm-one group of order $3^m+1=2nAB$. The factors are pairwise coprime, after omitting $A=1$ at 17. The coordinate generators are checked to have exact orders $A,B$. Their augmentations are one since their orders are odd. Spatial shifts generate the order-$n$ subgroup, and color negation gives its independent order-two factor. Removing these factors leaves all pairs $(i,j)\in\mathbb Z/A\times\mathbb Z/B$ once per norm sign.

Cubing the field element decimates the positions and multiplies both exponent coordinates by three. It fixes $e$ and sends $\chi$ to $-\chi$, absorbed by the color negation already allowed. The $m$th such decimation sends $(i,j)$ to $(-i,-j)$. Folding only the second coordinate is permissible because every $i$ is still tested. For $0<j<B/2$, if $j>B/4$ the folded triple $|3j-B|$ is strictly smaller than $j$. Endpoints cause no tie since $B$ is odd. Thus every nonzero orbit meets $1,\ldots,\lfloor B/4\rfloor$. The full order of 3 modulo $B$ is $2m$, so each unquotiented nonzero orbit contains exactly $2m$ residues.

At 53 the independent checker uses 27 as its orbit generator and tests both ends of the ordinary residue interval without folding intermediate products. Since $\gcd(3,52)=1$, the generated subgroup is the same. Testing 25 images and their negatives suffices because $27^{26}=-1\pmod B$. Distinct accepted indices represent disjoint orbits. Their mass $52(92,230,256-1)=B-1$ independently confirms coverage. At $j=0$ all five $i$ are tested. The four nonzero $i$ are conjugate under multiplication by three, accounting for the repeated Galois records in the census.

## Independent enumeration

The [C++ verifier](hopping_constant_review.cpp) directly enumerates all 1,701,700 labeled $(9,4,4)$ colorings at 17, using individual digit comparisons. After shifts 1 through 7, the survivor counts were 383,656, 83,436, 19,040, 3,672, 680, 204 and zero. A second direct pass considered every unlabeled partition into at most three colors by naming the color at position zero and then the first distinct color. It found 17 partitions at agreement seven, 17 at agreement fifteen and the monochrome partition.

At 53 the verifier reuses the two explicit generator vectors, certifies their orders and norms by literal polynomial multiplication, and uses separate tables of four-digit blocks. It encodes a word by its nonzero positions and the subset carrying digit two. Giant powers are updated by ordinary 53-coefficient convolution. For each representative surviving 16 shifts, the word is rebuilt from scratch from the two exponents, then its integer digits are compared at every nonzero shift.

The target run matched all stages of the original run. Of 461,151,280 representatives, 27,949,421 had the required composition. The last two candidates were $(i,j)=(4,103162990)$, with 21 agreements at its first failing shift 18, and $(1,123507991)$, with 15 agreements at its first failing shift 17.

The two-seed census tested 922,302,560 representatives. Of these 36,459,741 had an integral composition moment compatible with their norm. The counts after shifts 14 through 18 were 25, 13, 10, 8 and 6. All six passed every later shift. Each had $j=0$.

| Period | Sorted nonempty color classes | Agreement | Labeled words |
|---:|---|---:|---:|
| 17 | 1, 16 | 15 | 102 |
| 17 | 1, 8, 8 | 7 | 102 |
| 53 | 1, 52 | 51 | 318 |
| 53 | 1, 26, 26 | 25 | 318 |
| 53 | 13, 14, 26 | 19 | 1,272 |

Each row is one class under affine position changes and color permutations. At 53 the first row for that period arises from $e$ with $i=0$, the second from $\chi$ with $i=0$, and the third from $\chi$ with $i=1,2,3,4$. Each $j=0$ record supplies $2n$ distinct normalized words under shifting and negation, since both operations act by distinct nonzero field scalars. The three additive color shifts restore three distinct augmentations. At 17 each nonmonochrome unlabeled partition has six labelings. At either period there are also three labeled monochrome words with agreement $n$.

Build with `c++ -O3 -std=c++17 hopping_constant_review.cpp -o /tmp/hopping-review`. Run the executable separately with `17`, `53`, `census17` and `census53`. The seven-line `census53` standard output has SHA-256 `07b478bd0b8e946aa84cda85a5205bc4d0266612b580cac412ff1accd54123b9`. This finite classification uses the supplied generator vectors and independently checked polynomial identities, orbit coverage and word arithmetic. Its scope is these two prime periods.
