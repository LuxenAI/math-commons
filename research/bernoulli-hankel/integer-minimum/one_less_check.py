from fractions import Fraction as Q
from pathlib import Path
def wmom(m):
    coeff=[1]
    for k in range(1,2*m):
        coeff=[k*a-b for a,b in zip(coeff+[0],[0]+coeff)]
    return [sum(Q(a,i+j+1) for i,a in enumerate(coeff)) for j in range(5)]
def leading(mat):
    mat=[r[:] for r in mat]
    determinant=Q(1)
    for i in range(3):
        determinant*=mat[i][i]
        yield determinant
        for j in range(i+1,3):
            factor=mat[j][i]/mat[i][i]
            for k in range(i+1,3):
                mat[j][k]-=factor*mat[i][k]
def base(m,t):
    s=wmom(m)
    x=[[],[1],[1-t,2-t]]
    mat=[[(2*m-1)*s[i+j]-sum(s[a+b+1]*v*y for a,v in enumerate(x[i]) for b,y in enumerate(x[j])) for j in range(3)] for i in range(3)]
    return [v/s[0]**(j+1) for j,v in enumerate(leading(mat))]
def check(table_path):
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    for t in (Q(0), Q(1,129)):
        first,second,third = base(128,t)
        assert first == 255 and second > 1170 and third > 35
    print("Both exact endpoint forms at m=128 have positive leading determinants.")
    table = {}
    for row in table_path.read_text().splitlines():
        cells = row.split()
        if cells and cells[0].isdigit():
            table[int(cells[0])] = int(cells[1])
    for d in range(129):
        assert (table[d] <= d-1) == (d >= 8)
    print("The archived exact minima certify the finite cases d=0..128.")


if __name__ == "__main__":
    import sys
    table = (Path(sys.argv[1]) if len(sys.argv)>1 else
             Path(__file__).resolve().parent.parent / "threshold" / "staircase_220.txt")
    check(table)
