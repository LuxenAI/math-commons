# Completion of the mixed conjugated two-edit search at 53

At period **53** the normalized two-edit pattern $X_0=0\to P_0=1$, $X_1=1\to P_1=2$, with $P=\overline Y$ and agreement on the other 51 positions, cannot occur in a ternary Legendre pair. The [complete direct receipt](conjugate-two-search53-full.txt) covers $0\le k\le17$. These cases exhaust all possible middle-color asymmetries because the exterior contains only 17 middle digits. At period **59**, the same literal search excludes $0\le k\le12$. [Full 59 low-class receipt](conjugate-two-search59-low.txt)

Across all 53-point cases the signed transfer recurrence classifies 273,825,041 geometries containing 6,438,157,670,808 exterior fillings. Exactly 188,337 balanced fillings satisfy the binary lag equations. Each fails an exact lag agreement. For the period-59 classes through 12 the corresponding counts are 211,061,987 geometries, 275,514,112,458,120 fillings and 1,013,135 balanced survivors. The unrestricted existence problem remains open at both lengths. [Transfer and search proof](conjugate-two-search.md)

| Period | Asymmetric middle pairs | Signed geometries | Physical fillings | Balanced mod-four survivors | Exact |
|---:|---:|---:|---:|---:|---:|
| 53 | 11 | 16,040,376 | 426,305,406,240 | 12,614 | 0 |
| 53 | 12 | 21,278,100 | 213,152,703,120 | 6,174 | 0 |
| 53 | 13 | 42,384,048 | 126,056,467,824 | 3,880 | 0 |
| 53 | 14 | 40,252,128 | 36,016,133,664 | 1,020 | 0 |
| 53 | 15 | 59,572,424 | 23,630,692,576 | 716 | 0 |
| 53 | 16 | 40,510,786 | 2,953,836,572 | 100 | 0 |
| 53 | 17 | 43,381,926 | 1,545,651,612 | 40 | 0 |
| 59 | 11 | 67,913,016 | 26,499,882,830,400 | 98,528 | 0 |
| 59 | 12 | 109,451,108 | 17,666,588,553,600 | 66,200 | 0 |

Each higher class was exhausted in 16 disjoint shards with the frozen [native search](conjugate-two-search.cpp). The [independent counts](conjugate-two-search.py) reproduce both the geometry and filling counts for each of these 144 shards. A single receipt row retains its original partition by first two state changes and stage counts. To verify every higher class from this directory run

```sh
for k in 11 12 13 14 15 16 17; do
  python3 -IB conjugate-two-search.py --period 53 --k "$k" --receipt conjugate-two-search53-full.txt
done
for k in 11 12; do
  python3 -IB conjugate-two-search.py --period 59 --k "$k" --receipt conjugate-two-search59-low.txt
done
```

To replay a class, supply `--run /tmp/conjugate-two --dir /tmp/conjugate-two-shards` in place of `--receipt ...`, using the [build and small positive controls](conjugate-two-search.md#coverage-and-controls). An individual shard can be run separately with `--only` and its zero-based index.
