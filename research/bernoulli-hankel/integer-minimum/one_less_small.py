"""Certify H_d(d-1)>0 exactly for 8 <= d <= 128 among degrees 0..128."""
from runpy import run_path
from sys import argv
from flint import fmpq

if not __debug__:
    raise RuntimeError('Run with assertions enabled.')
checker = run_path(argv[1])
pivot_sign = checker['pivot_sign']
# At d=0 the only entry is B_1(-1). For d>=1 use the Bernoulli power-sum identity.
assert fmpq(-1) - fmpq(1, 2) < 0
for d in range(1, 8):
    m = d - 1
    moments = [fmpq.bernoulli(n + 1) / (n + 1) + sum(j**n for j in range(m))
               for n in range(2*d + 1)]
    sign, index = pivot_sign(moments, d)
    assert sign == -1
    print(f'H_{d}({m}): first negative pivot {index}')

# Degree nesting and positive integer shifts cover every j in [m+1,D].
covered = 7
for degree, m in [(8, 7), (9, 8), (10, 9), (11, 10), (13, 11), (15, 13),
                  (17, 15), (20, 17), (24, 20), (28, 24), (33, 28), (39, 33),
                  (47, 39), (56, 47), (67, 56), (80, 67), (96, 80), (115, 96),
                  (128, 115)]:
    assert m == covered < degree
    moments = checker['exact_moments'](degree, m, 'bernoulli')
    assert pivot_sign(moments, degree) == (1, degree)
    print(f'H_{degree}({m}): all {degree+1} pivots positive')
    covered = degree
assert covered == 128
print('H_d(d-1) fails for 0..7 and is positive definite for 8..128.')
