"""Small-prime square obstructions for three changed positions with reflected difference."""
from math import isqrt
from itertools import product
from pathlib import Path
import runpy

DATA={53:(3181,1275,2740,{(2,0,3):(2,485),(2,2,4):(4,3146),(2,3,0):(2,828)}),
      59:(709,551,227,{(2,0,3):(1,383),(2,2,4):(1,219),(2,3,0):(3,224)})}


def need(x,why):
    if not x:raise ArithmeticError(why)


def field(q,p,z,om):
    need(q>2 and all(q%i for i in range(2,isqrt(q)+1)) and (q-1)%(3*p)==0,"split prime")
    need(z!=1 and pow(z,p,q)==1 and om!=1 and pow(om,3,q)==1,"roots of unity")


def hval(p,key,q,z,om,j):
    t,a,b=key
    pieces=[pow(-om,e,q)*pow(z,k*j,q)%q for k,e in ((0,0),(1,a),(t,b))]
    return (4*(p+1)-3*sum(pieces)*sum(pow(v,-1,q) for v in pieces))%q


def reflected(p,key):
    t,a,b=key
    v={0:0,1:a%3,t:b%3}
    return any(all((c-i)%p in v and (v[(c-i)%p]+d)%3==phase for i,d in v.items())
               for c in range(p) for phase in range(3))


def main():
    direct=runpy.run_path(str(Path(__file__).with_name("three-direct.py")))
    for p,(q,z,om,proof) in DATA.items():
        field(q,p,z,om)
        # The short list is a contributing subset; other symmetric templates can
        # already be excluded by other tests. Do not assert coverage of all keys here.
        for key,(j,h) in proof.items():
            need(key in direct["keys"](p) and reflected(p,key),"unmatched template")
            need(hval(p,key,q,z,om,j)==h and pow(h,(q-1)//2,q)==q-1,"square witness")
        print(p,"prime",q,"three nonsquares",list(proof.values()))
    # Genuine period-five reciprocal pairs must stay possible at all embeddings.
    q,z,om=31,2,5
    field(q,5,z,om)
    for key in ((2,2,4),(2,3,0)):
        need(reflected(5,key) and all(pow(hval(5,key,q,z,om,j),(q-1)//2,q) in (0,1)
                                      for j in range(1,5)),"rejected period-five control")
    print("the two genuine period-five reciprocal templates pass")


if __name__=="__main__":main()
