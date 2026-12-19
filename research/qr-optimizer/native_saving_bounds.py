"""Four direct upper bounds on D for any missed one-symbol saving."""
from optimize import capacity

DISCOUNT=1106280
CUTOFF=7533


def ceil(a,b):
    return -(-a//b)


def middle(v,e,best):
    U=capacity(v,e)
    G=best+2
    P=ceil(63663+43*G,25)
    N=(562*U-840*G-DISCOUNT)//3158
    R=ceil(P-13*N+4,30)
    upper=3*U-5*G-4*R
    print(e,v,'U G Pmin Nmax Rmin Dmax',U,G,P,N,R,upper)
    return upper


def wide(v,e,best,cutoff=CUTOFF):
    assert cutoff==CUTOFF
    U=capacity(v,e)
    G=best+4
    J=(G-12)//32
    S=(3*U-5*G-CUTOFF)//10
    Z=ceil(CUTOFF+5*G+10*S,3)
    N=ceil(Z-32*(S+J)+4,13)
    upper=562*U-840*G-1124*S+556*J-3158*N
    print(e,v,'U G J S Z N Tmax',U,G,J,S,Z,N,upper)
    if upper>=DISCOUNT:
        assert upper-min(5192,6872)<DISCOUNT and Z==U
        N+=(Z-N)%4
        upper=562*U-840*G-1124*S+556*J-3158*N
        print('Only corner p=q=0, X',Z,'length at least',N,'Tmax',upper)
    return upper


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert middle(25,'L',4446)==7512<CUTOFF
    assert middle(21,'Q',898)==7480<CUTOFF
    assert wide(38,'H',3840)==1105918<DISCOUNT
    assert wide(40,'H',4476)==1101816<DISCOUNT


if __name__=='__main__':
    verify()
