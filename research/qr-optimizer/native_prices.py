"""Exact prices for fixed declared non-ASCII words. See NATIVE_PRICES.md."""
from collections import Counter
from itertools import product,groupby
from mappings import alphabet,units,HANZI
from guess import agrees
from cuts import factors
from optimize import solve, capacity, certify

def ranges(masks):
    r=0
    active=set()
    yield r
    for z in masks:
        active=active&z
        if not active:
            r+=1
            active=z
        yield r

def bound(text,words):
    assert all(not c.isascii() for c in text)
    masks=[{e for e,v in units(c).items() if v==w} for c,w in zip(text,words,strict=True)]
    assert all(masks)
    raw=b''.join(words)
    R=list(ranges(masks))[-1]
    rev=list(ranges(reversed(masks)))[::-1]
    I=0
    for index,z in enumerate(masks[:-1],1):
        if 3 not in z:break
        if rev[index]==R-1 and agrees(raw[:index],-3):
            I=1
            break
    disjoint=[20 if 20 in z else 29 if 29 in z else 0 for z in masks]
    tags=[20 if e==20 and len(w)==2 else 29 if e==29 and HANZI.get(c)==w else 0
          for c,w,e in zip(text,words,disjoint)]
    N=len(raw)
    U=sum(bool(x) for x in tags)
    K=tags.count(20)
    JK=sum(a==b==20 for a,b in zip(tags,tags[1:]))
    JH=sum(a==b==29 for a,b in zip(tags,tags[1:]))
    fk=fh1=fh2=0
    X=8*N+24*R-12*I
    Z=8*N+32*R-12*I
    for page,it in groupby(range(len(text)),key=disjoint.__getitem__):
        if not page: continue
        run=list(it)
        pure=all(tags[i] for i in run)
        if pure:
            fk+=page==20
            fh1+=page==29 and len(run)==1
            fh2+=page==29 and len(run)>1
        for native,chunk in groupby(run,key=tags.__getitem__):
            if not native:continue
            cluster=list(chunk)
            # Pure has no extra Byte, internal mixed needs one more.
            j=-1 if pure else int(cluster[0]!=run[0] and cluster[-1]!=run[-1])
            f=4*(page==29)
            X-=max(0,3*len(cluster)-12-f-j*12)
            Z-=max(0,3*len(cluster)-14-f-j*20)
    G=8*N+24*R
    L=G-X
    assert L>=12*I+3*fk
    assert Z-X>=8*R-6*fk-5*fh1-6*fh2
    assert G+8*R-Z<=3*U+6*fk+2*(fh1+fh2)+12*I
    assert G+8*R-Z<=5*U+4*K-6*JK-2*JH+12*I
    assert G+8*R-Z<=5*U-2*(JK+JH)+12*I+4*min(K-JK,L//3-4*I)
    return X,Z,R,U,K,JK,JH,I,fk,fh1,fh2,N

def exclusive():
    c=Counter()
    for ch,opts in alphabet():
        if ch.isascii():continue
        u=units(ch)
        for w in opts:
            z={a for a,b in u.items() if b==w}
            if 26 in z:
                assert z=={26}
            for p in (20,29):
                if p in z:
                    c[p]+=1
                    assert z=={p}
    assert c=={20:6935,29:7443}
    print('Exclusive page words',c,flush=True)

choices={'k':('駅',20),'b':('ｱ',20),'h':('我',29),'c':('А',29),'s':('Á',3),
         'o':('ø',3),'r':('א',10),'l':('¡',3),'d':('ط',24)}

def item(ids):
    items=[choices[i]for i in ids]
    t=''.join(c for c,e in items)
    words=[units(c)[e]for c,e in items]
    return t,words

def check(ids,verbose=False):
    t,words=item(ids)
    raw=b''.join(words)
    X,Z,R,U,K,JK,JH,I,fk,fh1,fh2,N=bound(t,words)
    fs=list(factors(t,raw,False))
    if len(fs)!=1 or fs[0][0]!=0:
        raise AssertionError((ids,fs))
    assert words==[x for x,_ in fs[0][1]]
    actual=tuple(solve(t,raw,i,False).bits for i in (0,1))
    assert actual==(X,Z),(ids,t,X,Z,actual)
    g=8*N+24*R
    raw_pre=8*N+32*R-5*U-4*K-12*I
    adjacent=raw_pre+6*JK+2*JH
    block=8*N+32*R-3*U-6*fk-2*(fh1+fh2)-12*I
    delta=X+8*R-6*fk-5*fh1-6*fh2
    if verbose: print(ids,t,raw.hex(),(X,Z),(R,U,K,JK,JH,I),'Z floors',raw_pre,adjacent,block,delta,flush=True)
    return Z-raw_pre,Z-adjacent,Z-block,Z-delta,I

def replay():
    exclusive()
    counts=Counter()
    hits=Counter()
    for k in range(5):
        for seq in product(choices,repeat=k):
            gs=check(''.join(seq)+'d')
            counts['inputs']+=1
            counts['prefix']+=gs[-1]
            for i,g in enumerate(gs[:-1]):
                counts['ties',i]+=not g
                if i:counts['improved',i]+=g<gs[0]
            for i,g in enumerate(gs[:-1]):
                hits[i]=max(hits[i],g)
    assert counts['inputs']==7381
    assert [counts['ties',i] for i in range(4)]==[6019,6421,6421,7381]
    print(counts,'max gaps',hits,flush=True)
    for ids in ['kd','hd','kkhd','skhhd','sskhhd','okd','lkd','kbkd','hchd',
                'b'+'k'*5+'d','b'+'k'*12+'bd','c'+'h'*7+'d','c'+'h'*13+'cd']:
        check(ids,True)
    for c,e,letter in [('b','k','K'),('c','h','H')]:
        for n in range(1,25):
            for l,r in ((c,''),(c,c),('',c),('','')):
                check(l+e*n+r+'d')
    print('192 long cluster checks',flush=True)

    text,words=item('kh')
    assert (text,b''.join(words).hex())==('駅我','8977ced2')
    assert tuple(solve(text,b''.join(words),i,False).bits for i in (0,1))==(54,58)
    assert bound(text,words)[:2]==(77,82)
    print('Implicit control',text,54,58)


def covered(ids):
    t,words=item(ids)
    raw=b''.join(words)
    X,Z,R,U,K,JK,JH,I,fk,fh1,fh2,N=bound(t,words)
    [(guess,f)]=factors(t,raw,False)
    assert guess==0 and [x for x,_ in f]==words
    assert tuple(solve(t,raw,i,False).bits for i in (0,1))==(X,Z)
    G=8*N+24*R
    H=U-K
    p=(G-X)//3-4*I
    m=min(K,p)
    w=G+8*R-Z
    simple=5*H+9*m+12*I
    refined=5*H-2*JH+3*m+6*min(m,K-JK)+12*I
    assert w<=refined<=simple<=5*U+4*m+12*I
    return (X,Z,R,U,K,I,m,w,simple,refined)

def replay_caps():
    counts=Counter()
    for n in range(5):
        for seq in product(choices,repeat=n):
            X,Z,R,U,K,I,m,w,simple,refined=covered(''.join(seq)+'d')
            counts['checked']+=1
            counts['naive rounded equal']+= w==5*U+4*m+12*I
            counts['simple improves']+= m<K
            counts['simple equal']+= w==simple
            counts['adjacent improves']+= refined<simple
            counts['adjacent equal']+= w==refined
    print(counts,flush=True)
    size=0
    for I in range(2):
        for K in range(9):
            for M in range(K+1):
                for H in range(5):
                    ids='s'*I+'d'+'kd'*M+'hd'*H+('bk'*(K-M)+'d' if K>M else '')
                    X,Z,R,U,k,i,m,w,simple,refined=covered(ids)
                    assert (U,k,i,m)==(K+H,K,I,M) and w==simple==refined
                    for residue in range(3):
                        L=Z+w-8*R-X+residue
                        assert (L//3)-4*I==M
                    size+=1
    assert size==450
    print('sharp family',size,'inputs at 3 residues')
    for ids in ('kbd','kbkd','bkbkbkbkd','sdkdhdbkbkbkd','skkbkbkbkd'):
        print(ids,covered(ids))

def version_examples():
    import v10_big5, v10_further, v10_qh, edge_prices
    for level,source in [('L',v10_further),('M',v10_further),('Q',v10_qh),
                         ('H',v10_big5),('H347',None)]:
        t,raw=source.example(level) if source else edge_prices.middle_example()
        [(guess,f)]=factors(t,raw,False)
        assert not guess
        x,z,r,u,k,jk,jh,i,fk,fh1,fh2,n=bound(t,[w for w,_ in f])
        assert (x,z)==tuple(solve(t,raw,a,False).bits for a in [0,1])
        g=8*n+24*r
        m=min(k,(g-x)//3-4*i)
        cap=g+8*r-12*i-5*(u-k)-9*m
        assert z>=cap
        assert z-x==8*r-6*fk-5*fh1-6*fh2
        if level in ('H','H347'):
            assert z==cap==(973 if level=='H' else 990)
        print('Version example',level,x,z,'count bound',cap,'width difference',z-x)


def threshold_examples():
    for level in 'HQML':
        x=capacity(9,level)+1
        z=capacity(10,level)
        g=x+7
        r=(z+24-g)//8
        n=(g-24*r)//8
        assert r>=9 and n>=r+5
        seq='d'*(n-r-5)+'dkdkdhdbkd'+('rd'*r)[:r-9]
        assert covered(seq)==(x+1,z+1,r,4,3,0,2,23,23,23)
        text,words=item(seq)
        for expanded in (False,True):
            v,plan,_=certify(text,b''.join(words),level,expanded)
            assert (v,plan.bits)==(11,z+1)
        print('One extra bit',level,x+1,z+1,v)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    replay()
    replay_caps()
    version_examples()
    threshold_examples()
