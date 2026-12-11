# A spectral obstruction to a single conjugate reflection

<!-- digest -->
At lengths 53 and 59, a normalized word with a conjugate reflection has peak nonprincipal Fourier power **above 113.6592 and 127.4008**, respectively. The Legendre-pair ceilings are 108 and 120. Thus even a single component of this type is impossible with an arbitrary mate. For each length an exact search isolates the unique minimizing word up to the stated symmetries.
<!-- /digest -->

## A test for one word

Let $p$ be 53 or 59 and $h=(p+1)/3$. As in the [affine reduction](README.md#why-reflections-suffice), a ternary Legendre pair has normalized digit counts $(h-1,h,h)$ on each row. Write $X_j=\omega^{x_j}$ with $\omega=e^{2\pi i/3}$, and use the unnormalized transform with positive exponential. At every $k\ne0$, transforming the combined periodic autocorrelation gives
$$
 |\widehat X(k)|^2+|\widehat Y(k)|^2=2(p+1).
$$
Thus each component has peak power at most $2(p+1)$. We use no further property of $Y$.

Suppose a translation puts $X_{-j}=\overline{X_j}$. Then $x_0=0$. Of the $m=(p-1)/2$ pairs $\{j,-j\}$, exactly $z=h/2-1$ have both digits zero. Each other pair has one digit 1 and one digit 2. Choose one representative $j$ per pair, and on each nonzero pair put $\epsilon_j=+1$ if its representative has digit 1, $-1$ otherwise. For $\theta_j=2\pi jk/p$ define
$$
 C_k=1+\sum_{\text{zero pairs}}2\cos\theta_j,\qquad
 S_k=\sum_{\text{other pairs}}\epsilon_j\,2\sqrt3\sin\theta_j.
$$
Each nonzero pair contributes $-\cos\theta_j-\epsilon_j\sqrt3\sin\theta_j$ to $\widehat X(k)$. Since the sum of all $p$ position characters is zero, the two amplitudes at $k,-k$ are $(3C_k\mp S_k)/2$. Consequently a proposed power cap $B$ holds exactly when
$$
 3|C_k|+|S_k|\le 2\sqrt B\qquad(1\le k\le m).
$$

## Complete search and certified rounding

The opposite pairs are indexed by representatives $2^i$ modulo $p$, $0\le i<m$, which exhaust the units modulo sign for each of these primes. A common decimation permutes the absolute frequency powers. It rotates the zero mask, potentially reversing some signs, so we keep the smallest mask in each rotation orbit and allow every orientation of its complementary pairs. The actual period of each mask contributes to the coverage count. Global conjugation reverses every sign and permutes the frequencies, so we may fix the last available sign positive. Anchored assignments need not count inequivalent classes when a mask has a shorter period.

[The driver](conjugate.py) certifies all weights by integer arithmetic. Let $D_0=2,D_1=x,D_{j+1}=xD_j-D_{j-1}$. The $m$ distinct numbers $2\cos(2\pi j/p)$ for $1\le j\le m$ are the roots of the degree-$m$ polynomial $1+\sum_{j=1}^mD_j$. Integer sign tests isolate all of them in disjoint intervals, then bisect to width $2^{-96}$. Their descending order fixes the indices. The identity $(2\sqrt3\sin\theta)^2=6-3(2\cos2\theta)$ and the known sign of the sine give the remaining intervals.

Set $L=2^{45}$. Each trigonometric weight times $L$ is checked within $1/2$ of its supplied integer. The scaled quantity $L(3|C_k|+|S_k|)$ therefore differs from its integer approximation by at most $e=\lceil(3z+h)/2\rceil$, which is 21 at 53 and 24 at 59. With $T=\lfloor2L\sqrt B\rfloor$, reject only above $T+e$. A value at most $T-e$ certifies the cap. Any survivor with a value between those thresholds would require more precision. The driver rejects a run with such unresolved cases.

[The C++ search](conjugate.cpp) rejects a zero mask if the first term alone exceeds the padded threshold. For each remaining mask it splits the signs into two groups, tabulates the signed contributions by subset sums, and tries their full Cartesian product. Frequencies with the smallest remaining allowances are tried first. At most 20 terms of magnitude below $4L$ enter a sine sum and at most nine of magnitude $2L$ enter a cosine sum besides the origin. Partial sums, bounds and differences fit in signed 64 bits. Counts fit in unsigned 64 bits.

## Results and sharpness

The first cap at each length is the necessary pair ceiling. A second, relaxed cap tests the positive branch of the search and identifies the minimum. The zero-pair totals are $\binom{26}8=1,562,275$ at 53 and $\binom{29}9=10,015,005$ at 59.

| Length | Cap | Zero-mask orbits | Anchored assignments | After zero-mask bound | Surviving assignments | Unresolved |
|---:|---:|---:|---:|---:|---:|---:|
| 53 | 108 | 60,115 | 7,879,393,280 | 1,562,902,528 | 0 | 0 |
| 53 | 114 | 60,115 | 7,879,393,280 | 2,051,014,656 | 1 | 0 |
| 59 | 120 | 345,345 | 181,060,239,360 | 28,748,283,904 | 0 | 0 |
| 59 | 132 | 345,345 | 181,060,239,360 | 48,179,445,760 | 16 | 0 |

The driver reconstructs every signed frequency of each relaxed-cap survivor in natural position order. If $a$ is the largest absolute rounded double amplitude, its peak power lies between $((a-e)/(2L))^2$ and $((a+e)/(2L))^2$. For the minimizing word, the driver verifies one strictly largest frequency and compares the upper power endpoint with every other survivor's lower endpoint. All words omitted at the relaxed cap have still larger peak power. Thus each displayed minimum is attained in a single orbit under translation, multiplication of indices by units and conjugation. This conclusion concerns the normalized conjugate-reflection class only.

**Length 53.** The exact minimum is the squared Fourier amplitude of the following word at frequency $+13$. It lies strictly between $113.6592963822$ and $113.6592963823$.

```text
00110111202112110002121020120102121000221221012220220
```

**Length 59.** The exact minimum is the squared Fourier amplitude of the following word at frequency $+48$. It lies strictly between $127.4008353504$ and $127.4008353505$.

```text
00220200101220221012021111201122012222101202110112020010110
```

## Replay

Run these commands in this directory with Python 3.8+ and a C++17 compiler with integer bit-count intrinsics. The program is single-threaded. Each command runs both caps at its length.

```sh
c++ -O3 -std=c++17 conjugate.cpp -o /tmp/tlp-conjugate
python3 -IB conjugate.py /tmp/tlp-conjugate --length 53
python3 -IB conjugate.py /tmp/tlp-conjugate --length 59
```

Add `--ceiling 132 --words /tmp/tlp-59-132.txt` to the length-59 command to write the 16 relaxed-cap survivors to a new file. The corresponding positive cap at 53 is 114. Use `--ceiling 108` or `--ceiling 120` at the respective length for the pair exclusion alone. The empty lists there require no further mate search. The [ordinary reflection problem](prime.md) is separate.
