"""Can a 13-L tie have a completed reader lead above three?"""
from argparse import ArgumentParser
from functools import cache
from io import StringIO
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_carry import FLAGS,changes,prices,table,trim
from native_flag import check
from native_records import COVER,WIDE_COVER,EXACT
from optimize import capacity

ROOT=Path(__file__).resolve().parent
WEIGHTS=ROOT/'native_tie_discount.txt'
BIAS=ROOT/'native_tie_bias.txt'


def possibilities():
    # A 13-L tie below lead three is already enumerated. Another
    # input must have one shift beyond three and no exterior cell.
    M=2721
    Pmin=capacity(12,'L')+1
    assert Pmin==2961
    assert 43*M-18*Pmin==63705<min(2*EXACT,EXACT+25*39)
    for P in range(Pmin,(43*M-EXACT)//18+1,2):
        for n in range(67,(M-828)//13+1,2):
            for r in range(3,n+1):
                k,rem=divmod(13*n+30*r-P,4)
                if rem or k<1 or 2*k>=r:
                    continue
                Z=P+2*r
                if 5*M-2*Z<COVER:
                    continue
                for s in range(max(32,2*k+1),n+1):
                    if 27*(M+2*s)-11*Z<WIDE_COVER:
                        continue
                    for j in range(k,min(k+n-r,s-k-1)+1):
                        e,rem=divmod(M-13*n-18*s+4*j,12)
                        if not rem and e>=31 and 1<=s-e<=2*k:
                            yield M,P,n,r,k,s,j,e


def read(path):
    V,L,P={},{},{0:0}
    with path.open() as f:
        p,a,b=map(int,next(f).split())
        for row in f:
            tag,*data=row.split()
            vals=list(map(int,data))
            if tag=='p':
                j,w=vals
                assert j not in P
                P[j]=w
            elif tag=='l':
                e,z,i,o,w=vals
                assert ((e,z),i,o) not in L and (i,o) in FLAGS
                L[(e,z),i,o]=w
            else:
                assert tag=='v'
                x,y,*cs=vals
                for c in cs:
                    assert c not in V
                    V[c]=x,y
    assert 0<a<b and 0<p<13*b
    assert (len(V),len(P),len(L))==(10404,369,119)
    assert L[(15,31),0,0]+V[177][0]==p+30*(b-a)
    return p,a,b,V,L,P


def data(path):
    p,a,b,V,L,P=read(path)
    join,extend=prices(a,b,1,1)
    labels=[None]+sorted({j for j,i,o in L})
    idx={s:i for i,s in enumerate(labels)}
    assert len(idx)==57
    @cache
    def H(k,i,o):
        return min(v-join(j,k) for (j,u,w),v in L.items() if (u,w)==(i,o))
    @cache
    def cost(s,k):
        j,v=extend(s,k)
        return j,v-13*(b-a)+p

    dual,_,rows=changes(list(table()),V,P,idx)
    rows=trim(rows)
    maxdelta={}
    for _,c,_,x,y,t,flag,*deltas in rows:
        for f,(i,o) in enumerate(FLAGS):
            if not c and i!=o:
                continue
            j=i if flag==2 else flag
            v=o
            for z in (x,y):
                if z and z not in dual:
                    v=int(z==183)
            key=labels[t],i,o,j,v if c else j
            maxdelta[key]=max(maxdelta.get(key,-10**12),deltas[f])
    for reverse in (False,True):
        slack=[]
        for (k,i,o,j,v),delta in maxdelta.items():
            for s in labels:
                if reverse or (s,i,o) in L:
                    n,w=cost(s,k)
                    inc=w-delta+(H(n,i,o)-H(s,j,v) if reverse else L[s,i,o]-L[n,j,v])
                    assert inc>=0
                    slack.append(inc)
        print('Reverse' if reverse else 'Forward','checks',len(slack),'minimum slack',min(slack))
    for s in labels:
        for k in labels[1:]:
            assert cost(None,k)[1]-cost(s,k)[1]==join(s,k)

    output=StringIO()
    print(idx[15,31],H(None,0,0),len(dual),*sorted(dual),file=output)
    for s in labels:
        for i,o in FLAGS:
            print(L.get((s,i,o),-999999999),H(s,i,o),file=output)
        for k in labels[1:]:
            n,w=cost(s,k)
            print(idx[n],w,file=output)
    for row in rows:
        print(*row,file=output)
    return output.getvalue()


def verify(left,right):
    assert __debug__ and left>255 and right>255
    p,a,b,*_=read(WEIGHTS)
    counts=list(possibilities())
    rows=[(p*n+b*(M-13*n)-a*(P-13*n),n) for M,P,n,*_ in counts]
    low,high=min(n for _,n in rows),max(n for _,n in rows)
    assert (low,high)==(113,133)
    target=max(rows)[0]
    print('Candidates',len(rows),'length range',low,high)
    print('Score coefficients',p,b,-a,'maximum',target,'threshold units',1+target//b)
    text=data(WEIGHTS)
    check(text,BIAS)
    flags=['-DGAIN_COVER','-DCOVER','-DFLAG_PRICE','-DINDEX_CUT','-DCUT_PROGRESS',f'-DPRICE_SCALE={b}']
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'cut'
        run(['g++','-std=c++17','-O3',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        result=check_output([exe,str(left),str(right),BIAS,'joins'],text=True,input=text)
    assert result.startswith('Mark any lead above three\n') and 'Cheaper joins covered ' in result
    if (left,right)==(537,780):
        assert b*(left+right)==1106280
        assert 'Cheaper joins covered 0' in result.splitlines()
    print(result,end='')
    if b*(left+right)>target:
        print('Any 13-L tie stays at lead three or less')
    else:
        print('Pilot only')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('left',type=int)
    parser.add_argument('right',type=int)
    verify(**vars(parser.parse_args()))
