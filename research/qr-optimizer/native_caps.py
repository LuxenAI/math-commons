"""Sharp declared QR reductions at all four levels through completed lead four."""
from hanzi_bound import fraction
from native_short import LONG
from native_windows import check
from optimize import capacity

# Shifted width band -> (wide aligned coefficient, shifted coefficient, minimum).
WEIGHTS = {1:(2,5,7055),2:(11,27,39190)}


def margin(level,v,u):
    x = capacity(v-1,level)+1
    y = capacity(u,level)
    if u<10:
        y += 3*(y//25)
    a,b,bound = WEIGHTS[1 if u<27 else 2]
    return bound+a*x-b*y


def ceilings():
    total = examined = 0
    for level,_,v0,u0,x,y in LONG:
        assert capacity(v0-1,level)<x<=capacity(v0,level)
        assert capacity(u0-1,level)<y<=capacity(u0,level)
        assert margin(level,v0,u0)<=0
        best = fraction(v0,u0)
        excluded = []
        for v in range(2,41):
            for u in range(1,v):
                examined += 1
                if fraction(v,u)<best or v-u>v0-u0:
                    deficit = margin(level,v,u)
                    assert deficit>0,(level,v,u,deficit)
                    excluded.append((deficit,v,u))
        assert len(excluded)==dict(L=481,M=495,Q=518,H=550)[level]
        total += len(excluded)
        print(level,'maximum area saving',1-best,'and drop',v0-u0,'at',v0,'to',u0,
              'excluded',len(excluded),'closest (margin, v, u)',min(excluded))
    assert examined==3120 and total==2044
    assert margin('Q',37,25)==margin('H',38,27)==1
    print('Candidates',examined,'all better pairs excluded',total)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for band in WEIGHTS:
        check(4,band=band)
    ceilings()
