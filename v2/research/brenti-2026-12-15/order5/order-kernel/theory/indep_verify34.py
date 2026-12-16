"""Independent (sympy) re-verification of the 1-D certificates used for the order-3 (a0=4) and order-4 (a0=5) chains:
  order 3: ECT(3,4), ECT(2,5)            -> G*(3,4)
  order 4: ECT(4,5), ECT(3,6), ECT(2,7), H_2 for (4,5) -> G*(4,5)
(H_1 for (4,5) is the plain K_{3,6}(5,x1,x2), covered by G*(3,6).)"""
from indep_verify import ect, H1
for (m, a) in [(2, 5), (3, 4), (2, 7), (3, 6), (4, 5)]:
    ect(m, a)
H1(4, 5)
