# Two successive digit changes under mate conjugation

Write the two physical words as $X$ and $\overline P$, using digits $0,1,2$ for $1,\omega,\omega^2$. Suppose $X,P$ agree outside positions 0 and 1, with $X_0=0,P_0=1$ and $X_1=1,P_1=2$. At periods **53 and 59**, this geometry is impossible for every $k\le10$, where $k$ counts unequal memberships in the middle color 1 across the exterior opposed pairs $\{-j,1+j\}$. The [per-shard receipt](conjugate-two-search-low.txt) includes every $k$ from zero through ten, including the empty cases one and two. Every physical completion surviving the mod-four test is checked at its exact lag agreements. The placement of conjugation on the mate is essential to the statement.

## Transfer states from literal winding

Let $p=3h-1=2m+1$. Both $X$ and $P$ have digit counts $h-1,h,h$ in some order. Their two prescribed edits force each exterior color to occur $h-1$ times. Define $W_x(s)$ as the number of digit differences equal to 1 minus the number equal to 2 at lag $s$, and $M_x(s)$ as the number of agreements. The exact pair condition at every nonzero lag is
$$W_X(s)=W_P(s),\qquad M_X(s)+M_P(s)=2h-2.$$
The first equality accounts for conjugating $P$. It suffices to check $1\le s\le m$.

Put $L_j=x_{-j}$, $R_j=x_{1+j}$ for $1\le j<m$ and let $c=x_{m+1}$. Write $b_l=\mathbf1_{L_j=1}$, $b_r=\mathbf1_{R_j=1}$ and $K_j=\mathbf1_{L_j=0}+\mathbf1_{R_j=0}$. Set $u_j=K_j+b_l$. At lag one the directed edge joining the two edits is unchanged. The other two affected edges give $W_P(1)-W_X(1)=3(\mathbf1_{R_1=0}-\mathbf1_{L_1=2})$, hence $u_1=1$. For $s=j+1$ strictly between 1 and $m$, cancellation reads
$$\mathbf1_{R_j=2}-\mathbf1_{L_{j+1}=2}+\mathbf1_{R_{j+1}=0}-\mathbf1_{L_j=0}=0.$$
This follows by changing each affected digit separately. Advancing a source digit by one changes the signed edge value by $3\mathbf1_{\text{old difference}=2}-1$, and the incoming edge has the opposite sign. The displayed identity is $u_{j+1}=K_j+b_r$. At lag $m$ the two middle indices coincide and give $u_m=1-\mathbf1_{c=2}+\mathbf1_{c=0}$. These conditions also suffice for equal winding at every lag.

The state stays between 0 and 2. An asymmetric middle pair makes one unit change, and the direction uniquely determines its two digits given the state. At a rest in state 0 the only pair is $22$, while a rest in state 2 requires $00$. A rest in state 1 allows $02,11,20$. The endpoint digit is $2-u_m$. The exterior count of zeros minus twos is $2\sum_{j=1}^m(u_j-1)$, since each opposed pair contributes $u_j+u_{j+1}-2$ and the endpoint contributes $u_m-1$. Thus the total signed area must vanish. If there are $k$ changes and $F$ rests in state 1, exactly $t=(h-1-k-\mathbf1_{u_m=1})/2$ of these rests must be $11$. The other $F-t$ each have two choices. Such a path therefore contributes $\binom Ft2^{F-t}$ physical words when $t$ is an integer in $[0,F]$.

## Linear congruences directly from agreement counts

For a fixed path take the filling $02$ on its $F$ free pairs as baseline. Let each pair have two Boolean indicators for changes to $11$ and $20$, initially both zero. The physical choices allow at most one indicator per pair. The total agreement is always even. For a fixed lag the two comparisons between any two distinct free pairs that are exchanged by reflection have equal values because each free pair has right digit $2-\text{left digit}$. The two words $X,P$ agree on those positions. Thus the inter-pair contribution has multiplicity four, including after changing either or both local choices. Comparisons contained in one free pair involve only its own choice. It follows that the half-agreement profiles modulo two are affine in this one-hot representation on its physical domain. Each column is the literal difference between one changed profile and the baseline.

The [native search](conjugate-two-search.cpp) solves this Boolean linear system by tracking the input combination giving each pivot and null vector. It traverses every solution by Gray code, rejects simultaneous choices of $11$ and $20$ at any site, and requires exactly $t$ choices of $11$. For each remaining physical word it checks exact agreements and verifies the directed winding of any exact hit.

The accelerated columns have a direct comparison with the literal calculation (`--check-columns`). On a free pair the correction $M_P-M_X$ is independent of its choice. Indeed, at either lag involving an edited site, the contributions are $d_0(v)+d_1(2-v)=0$ or $d_1(v)+d_0(2-v)=0$, where $d_0(v)=\mathbf1_{v=1}-\mathbf1_{v=0}$ and $d_1(v)=\mathbf1_{v=2}-\mathbf1_{v=1}$. Thus the column is just the change in $M_X(s)\bmod2$. A single-site change from $a$ to $b$ toggles this parity once for each neighbor at offset $\pm s$ in a color-$a$ or color-$b$ block. The code implements those tests simultaneously at all lags with two rotations and reflection. When $02$ changes to $11$, changing the left site first toggles its membership in the right site's comparison block, requiring the correction at $\pm(1+2j)$. For $02\to20$ the union of the two tested color blocks is unchanged. These formulas use only the physical indicators.

## Coverage and controls

For $k\ge2$ partition by the first two change locations $f<g$ in increasing lexicographic order. Both possible signs of the first excursion are included. A shard contains the pairs $(f,g)$ whose zero-based rank equals the shard index modulo 16. At $k<2$ all cases belong to shard zero. During traversal a suffix table of possible signed areas discards a prefix only if no suffix with the required number of changes can cancel its area. A second bound discards it when too few remaining rests could still be $11$.

The [checker and resumable runner](conjugate-two-search.py) computes a separate dynamic program for each shard. It counts suffixes by remaining changes, remaining signed area and free rests, and recovers both the geometry count and the exact number of physical words. It rejects missing or duplicate shards. Its runner leaves completed shard files in place and writes new results atomically. A native row gives $p,k$, shard, number of shards, geometries, physical words, soluble geometries, unrestricted binary solutions, maximum nullity, physically interpretable binary solutions, balanced solutions and exact hits.

The [small direct verifier](conjugate-two-search-literal.cpp) independently assigns every balanced exterior at periods 5, 11 and 17 before testing all literal lags. Its equal-winding, modulo-four and exact counts coincide with the search at each $k$. It recovers one actual period-5 pair. At 17 it finds 344 equal-winding words for $k=3$ and 172 for $k=4$, including six modulo-four survivors in the latter. The planted control replaces the desired agreement profile on each geometry by that of a known balanced filling. It checks every fast column against the literal calculation and recovers every chosen filling, across 16 geometries at length 17 with $k=3$ and 26 with $k=4$. [Small direct counts](conjugate-two-search-small.txt)

```sh
c++ -O3 -std=c++17 conjugate-two-search.cpp -o /tmp/conjugate-two
c++ -O3 -std=c++17 conjugate-two-search-literal.cpp -o /tmp/conjugate-two-literal
/tmp/conjugate-two-literal | diff - conjugate-two-search-small.txt
/tmp/conjugate-two 17 3 --planted --check-columns
/tmp/conjugate-two 17 4 --planted --check-columns
python3 -IB conjugate-two-search.py --period 59 --k 4 --receipt conjugate-two-search-low.txt
python3 -IB conjugate-two-search.py --period 59 --k 4 --run /tmp/conjugate-two --dir /tmp/conjugate-two-shards
```
