# A half-size restriction for the six-lag search at 59

The [six-lag arithmetic tests](one-split-six.md) leave 38 possible first rows. For each row, use the batch's normalization by dilation and translate the mate's deficient digit class to centroid zero. Let \(a,b\) count its sites in \(\{1,\dots,29\}\) and \(\{-1,\dots,-29\}\), and let \(c\) indicate membership of zero. Each deficient set has size 19, so \(a+b+c=19\). **Both half sizes must be at least eight**.

Conjugation and reversal of the mate preserves its autocorrelation and exchanges the halves. The batch thus uses split index \(2\min(a,b)+c\). If either half contained at most seven sites, its index would be at most 15. The two groups below contain 44 tested first rows, including all 38 arithmetic residuals, and cover every such cut across all three first-moment slices. Each new cut was generated from its original packet; the replay verifies the input, independently counts the half-subset joins and retests each emitted mask at primes 709 and 827.

| Normalized group | Split indices | Slice count per split | First-prime row/mask records | Survived second prime |
|---|---|---:|---:|---:|
| 59-1-0 | 0–15 | 3 | 1,692 | 0 |
| 59-2-0 | 0–15 | 3 | 1,202 | 0 |

The [migration checkpoint](search-checkpoint.md) supplies splits 0–14. The [six raw continuation cuts](one-split-six-59-through15.json.gz) supply split 15. The [replay](one-split-six-59-through15.py) reads both inputs without launching a search:

~~~sh
python3 -IB one-split-six-59-through15.py
~~~

The remaining half-size possibilities are \((8,11),(9,10)\) if \(c=0\), and \((8,10),(9,9)\) if \(c=1\), up to interchange. Completing splits 16–19 will test these cases.
