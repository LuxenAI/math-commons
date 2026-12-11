# A single unequal opposed pair with an unrestricted mate

Suppose a component differs from its ordinary reflection in exactly two positions. At length **53** its directed counts and individual Fourier ceiling allow **6, 8, 10, 12, 14 or 16** nonreal autocorrelation lags, counted up to sign. The [separate arbitrary-mate proof](one-split-six.md) excludes six at 53, raising the lower bound for a pair to eight. At **59** the possibilities are **6 through 18 in steps of two**. At every such lag the two directed transition counts differ by exactly three. The two components in any pair must have opposite winding at each lag. This result applies with an arbitrary mate. The [two-component argument](one-split-pair.md) separately rules out one split in both components.

## The number of exceptional lags

Write \(p=3h-1\) with even \(h\). Translation moves the reflection center to 0, and dilation moves the split sites to \(1,-1\). All other noncentral digits occur in equal opposed pairs. The unique deficient color has odd size \(h-1\). Counting these parities shows that the third color \(A\), absent at the split, has size \(h\). The deficient color can be named \(B\) and placed at \(+1\); the other majority \(C\) then occupies 0 and \(-1\). Neither split site nor the center is in \(A\).

With cyclic digit order \(A,B,C\), let \(w(s)\) be the number of positive minus negative transitions at shift \(s\), divided by three. The net flows \(A\to B\), \(B\to C\) and \(C\to A\) are equal, by conservation of each digit. Since \(A\) is symmetric and \(B-B^*=\mathbf{1}_{+1}-\mathbf{1}_{-1}\), this gives
\[
                         w(s)=A(s-1)-A(s+1).
\]
Consequently the number of its nonzero values up to sign is the number of cyclic runs of \(A\) in stride 2. Read the first half of this cycle at sites \(2,4,\ldots,p-3\). The zero at the center and the two adjacent zeros at the far boundary separate this half from its mirror. If the half has \(j\) runs, the full cycle has \(r=2j\), and the number of distinct normalized masks for \(A\) is
\[
 {h/2-1\choose j-1}{(p-1)/2-h/2\choose j}.
\]
This counts placements with positive run lengths and at least one zero between successive runs. For a fixed \(A\), exactly half of the remaining free opposed pairs receive digit \(B\).

## A necessary test at both signs of each frequency

Put \(z=\exp(2\pi i/p)\), \(a_k=\sum_{j\in A}z^{kj}\in\mathbb R\), and \(v_k=\sum_{j\in B}z^{kj}-\sum_{j\in C}z^{kj}\). Its real part is \(-1+2\sum_{j\text{ free}}\epsilon_j\cos(2\pi kj/p)\), for the balanced signs \(\epsilon_j\) on the free half. Its imaginary part is \(2\sin(2\pi k/p)\). In the phase word \(X=A+\omega B+\omega^2 C\), taking the larger of the two powers at \(k,-k\) gives the exact identity
\[
 4\max(|X(z^k)|^2,|X(z^{-k})|^2)
 =(3|a_k|+2\sqrt{3}|\sin(2\pi k/p)|)^2+3(\Re v_k)^2.
\]
An actual pair makes this quantity at most \(8(p+1)\) at every nonzero frequency. At scale \(S=2^{24}\), the certified cosine entries have error less than 1. The absolute anchor sum in scaled units can be reduced by \(h\) to obtain a lower bound. An upper bound on the absolute cosine gives a lower bound for the sine via integer square root. The permitted interval for \(S\Re v_k\) is enlarged by \(p-h-2\), the number of free sites contributing rounded cosines. Every exclusion is therefore outward. The counts in the table are possibilities under these enclosures.

| Length | Masks passing the anchor test at six lags | Normalized words at six lags | Normalized candidates at all lag counts |
|---:|---:|---:|---:|
| 53 | 53 | 427 | 319,730 |
| 59 | 23 | 251 | 2,559,046 |

At six lags a second check computes the directed counts in physical digits and certifies every candidate against the actual ceiling using a separate \(2^{36}\) grid for \(3p\)-th roots. For an interval straddling the ceiling, exact cyclotomic divisibility tests equality. All 678 candidates pass. The complete candidate sets at larger lag counts use the outward filter. The [counts and ordered digests](one-split-spectrum-counts.json) give the results for every run level and both lengths.

## Reproduce

Compile the [enumerator](one-split-spectrum.cpp). The [checker](one-split-spectrum.py) verifies both independent cosine enclosures and enumerates all normalized words directly at lengths 5, 11 and 17. The known small positive power-feasible counts are 0, 1 and 2.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 one-split-spectrum.cpp -o "$D/single"
python3 -IB one-split-spectrum.py --controls "$D/single"
python3 -IB one-split-spectrum.py --grid 53 > "$D/g53"
python3 -IB one-split-spectrum.py --grid 59 > "$D/g59"
"$D/single" 53 53 digits < "$D/g53" > "$D/53"
"$D/single" 59 59 digits 0 2 < "$D/g59" > "$D/59a"
"$D/single" 59 59 digits 1 2 < "$D/g59" > "$D/59b"
python3 -IB one-split-spectrum.py --period 53 --audit "$D/53" --check-six --compare one-split-spectrum-counts.json
python3 -IB one-split-spectrum.py --period 59 --audit "$D/59a" "$D/59b" --check-six --compare one-split-spectrum-counts.json
~~~

For the six-lag calculation alone, use maximum run count 6 in place of 53 or 59. The reference digests above use the stated full-run shard order. A full 59 replay emits about 2.6 million rows.
