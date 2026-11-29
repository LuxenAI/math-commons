from drive import *
import sys
# 5+3: the five-term maximizer y (conductor 140) plus three arbitrary roots of mu_N.
y140 = [5, 7, 45, 63, 125]
for N in [int(a) for a in sys.argv[1:]]:
    assert N % 140 == 0
    f = N // 140
    run(f"8a_{N}", N, [f * e for e in y140], 3, 36)
