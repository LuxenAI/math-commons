from drive import *
from ref import Cyc
import random
# 1. exact_vanish / exact_pg against the polynomial arithmetic of ref.py
rng = random.Random(1)
for N in (60, 84, 132, 180, 210, 330):
    F = Cyc(N)
    for _ in range(300):
        X = [0] + [rng.randrange(N) for _ in range(rng.choice([2, 3, 4, 5]))]
        a = F.pg_order(X); b = exact_pg(N, X)
        assert a == b, (N, X, a, b)
print("exact_pg agrees with polynomial arithmetic")
# 2. witnesses
print(exact_pg(1540, [55, 77, 495, 693, 1375, 140, 1400]), shortness(1540, [55, 77, 495, 693, 1375, 140, 1400]))
print(exact_pg(1820, [65, 91, 585, 819, 1625, 140, 420, 1260]), shortness(1820, [65, 91, 585, 819, 1625, 140, 420, 1260]))
# 3. positive control for the scanner: 5-term core y in mu_1540 plus two free roots must find |PG| = 24
y = [55, 77, 495, 693, 1375]
run("ctl7", 1540, y, 2, 23)
