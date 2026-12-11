# Cyclically invariant resolutions on one extra point

<!-- digest -->
The balanced three-color hopping problem at odd length $n=3h-1$ also asks for a resolvable $2$-$(3h,h,h-1)$ design whose cyclic group fixes one point, acts regularly on the other $n$ points, and preserves the resolution. This group must act regularly on the parallel classes as well. Among the nine odd prime lengths $2\bmod3$ through 59 the answer is yes only at 5 and 11. The length-11 balanced word is a published design. Its explicit affine map is given below.
<!-- /digest -->

## Connection and scope

A parallel class partitions the $3h$ points into three blocks of size $h$. In a $2$-$(3h,h,h-1)$ design each point appears in $(3h-1)(h-1)/(h-1)=n$ blocks, so a resolution has $n$ classes. Suppose $G=\mathbb Z_n$ acts regularly on the finite points and fixes $\infty$. If the group preserves a resolution, the stabilizer of any class fixes its block through $\infty$ and permutes the other two. The kernel of that permutation action fixes all three blocks. It acts freely on the finite points, hence its order divides the $h-1$ finite points in the block through $\infty$ and the $h$ points of either other block. The kernel is trivial. A class stabilizer thus has order at most two. For odd $n$ every stabilizer is trivial and the $n$ classes form one orbit.

Delete $\infty$ from one class. The resulting cyclic partition has sizes $(h-1,h,h)$. For any $s\ne0$ the number of blocks in all translated classes containing $0$ and $s$ equals the number of pairs $(i,i+s)$ in one finite block of this starting class. This is $M(s)=h-1$. Conversely, develop a partition with that agreement count by adjoining $\infty$ to the short block and taking all translations of the class. Each pair of finite points is covered $h-1$ times by the same argument. A pair containing $\infty$ is covered $h-1$ times since its finite point belongs to exactly that many translates of the short block. This general converse counts developed blocks with multiplicity. The positive examples here have no repeated blocks.

Buratti, Yan and Wang give the general transitive-resolution correspondence in [Theorem 2.2](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v17i1r139/pdf#page=4). The stabilizer calculation above supplies transitivity for the present odd three-block case. An automorphism of the underlying incidence structure need not preserve any chosen resolution. The exclusions apply only to resolutions preserved by the specified cyclic group.

## Consequences of the word calculations

* At $n=5$ the word in the [hopping table](hopping.md) develops into a cyclically invariant one-factorization of $K_6$. At 11 the construction below gives the positive case.
* At $n=17,23,29,41,47,53,59$ the two [prime](hopping-constant.md) [censuses](hopping-split.md) exclude $M(s)=(n-2)/3$ at every nonzero shift. Consequently none of the corresponding designs admits the stated action on a resolution.
* More generally, if $n$ is odd, $9\mid n+1$ and $3^j\equiv-1\bmod n$ for some $j$, the [modular vanishing argument](hopping.md#why-the-averaging-bound-can-be-too-small) rules out this resolution. This includes $n=125$ and every prime $17\bmod36$. It applies whether or not the design has a resolution with other symmetries.

## The published example at 11

[Morales and Velarde, 2001, pp. 386 and 400](https://doi.org/10.1002/jcd.1019) classify five nonisomorphic resolvable $2$-$(12,4,3)$ designs. One has an automorphism group of order 11. They give a previously known cyclic development with finite blocks $\{0,1,3,7\},\{2,4,9,10\}$ and $\{5,6,8,\infty\}$. After deleting $\infty$ the common affine map $i\mapsto5i+8\bmod11$ carries these three blocks to the color classes of our word `02210011212`, up to permuting the colors. Neither this construction nor its existence is new.

The [short checker](hopping_design.py) verifies the map and all 66 point-pair multiplicities. It finds 33 distinct blocks in three translation orbits. Choosing one block from each orbit gives precisely eleven disjoint covering triples, all translates of the given starting class. Any invariant resolution must use each of these three block orbits exactly once per class, since its eleven classes are translates. Thus the published design has precisely one resolution invariant under this order-11 group. The [direct enumeration](hopping_split_check.py) confirms the resulting 660 labeled words.

These results identify the 11-case with earlier literature. The earlier [prior-art note](hopping-prior-art.md) covers the other residue class. The sources checked here do not establish priority for the exclusions at the larger split primes.
