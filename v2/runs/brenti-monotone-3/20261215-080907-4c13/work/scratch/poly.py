# tiny sparse polynomial arithmetic: dict of exponent tuples -> Fraction/int
from fractions import Fraction
class P:
    __slots__=('d','nv')
    def __init__(self,d,nv): self.d=d; self.nv=nv
    @staticmethod
    def var(i,nv):
        e=[0]*nv; e[i]=1; return P({tuple(e):1},nv)
    @staticmethod
    def const(c,nv): return P({(0,)*nv:c} if c else {},nv)
    def __add__(s,o):
        if not isinstance(o,P): o=P.const(o,s.nv)
        d=dict(s.d)
        for k,v in o.d.items():
            w=d.get(k,0)+v
            if w: d[k]=w
            else: d.pop(k,None)
        return P(d,s.nv)
    __radd__=__add__
    def __neg__(s): return P({k:-v for k,v in s.d.items()},s.nv)
    def __sub__(s,o): return s+(-o if isinstance(o,P) else -o)
    def __rsub__(s,o): return (-s)+o
    def __mul__(s,o):
        if not isinstance(o,P):
            if o==0: return P({},s.nv)
            return P({k:v*o for k,v in s.d.items()},s.nv)
        d={}
        for k1,v1 in s.d.items():
            for k2,v2 in o.d.items():
                k=tuple(a+b for a,b in zip(k1,k2)); w=d.get(k,0)+v1*v2
                if w: d[k]=w
                else: d.pop(k,None)
        return P(d,s.nv)
    __rmul__=__mul__
    def iszero(s): return not s.d
    def key(s): return tuple(sorted(s.d.items()))
def det2(a,b,c,d): return a*d-b*c
def det3(M):
    (a,b,c),(d,e,f),(g,h,i)=M
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
