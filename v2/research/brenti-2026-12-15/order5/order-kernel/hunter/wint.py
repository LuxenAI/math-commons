# exact fully-confluent Q (Wronskian/t!) at integer points x=j: det of first m power coefficients of pieces L[a+i][j]
import sys
from bsk import pieces_exact, det_fraction
from fractions import Fraction
def W_int(m,a,j):
    A=[[ (pieces_exact(a+i)[j][t] if (j < a+i and t < a+i) else Fraction(0)) for t in range(m)] for i in range(m)]
    return det_fraction(A)
mlo,mhi,amax=map(int,sys.argv[1:4])
for m in range(mlo,mhi+1):
    negs=[]
    for a in range(1,amax+1):
        bad=[(j,float(W_int(m,a,j))) for j in range(0,a+m-1) if W_int(m,a,j)<0]
        if bad: negs.append((a,[b[0] for b in bad], min(b[1] for b in bad)))
    print(m, 'a with negative integer-point Wronskian (a, js, min):')
    for n in negs: print('   ',n)
    sys.stdout.flush()
