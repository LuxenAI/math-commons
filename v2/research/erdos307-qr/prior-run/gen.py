# Generates params.h for search.c: primes <= Y, weights 1/p, Legendre parity columns.
import sys
Y=int(sys.argv[1])
ps=[p for p in range(2,Y+1) if all(p%d for d in range(2,int(p**.5)+1))]
n=len(ps)
def L(r,p):  # 1 if r is a non-residue mod odd prime p
    return 1 if pow(r%p,(p-1)//2,p)==p-1 else 0
col=[0]*n; R=0; odd=0
for i,p in enumerate(ps):
    if p==2: continue
    odd|=1<<i
    par=0
    for j,r in enumerate(ps):
        if j!=i:
            l=L(r,p); par^=l
            if l: col[j]|=1<<i
    if par: R|=1<<i
def u128(x): return "(((u128)0x%016xULL)<<64)|0x%016xULL"%(x>>64,x&((1<<64)-1))
S=sum(1.0/p for p in ps)
with open("params.h","w") as f:
    f.write("#define N %d\n"%n)
    f.write("static const int PR[N]={%s};\n"%",".join(map(str,ps)))
    f.write("static u128 COL[N];\nstatic u128 RR, ODD;\n")
    f.write("static void init(void){\n")
    for j in range(n): f.write(" COL[%d]=%s;\n"%(j,u128(col[j])))
    f.write(" RR=%s;\n ODD=%s;\n}\n"%(u128(R),u128(odd)))
    f.write("static const double BUDGET=%.17g;\n"%(S-2.0+1e-9))
