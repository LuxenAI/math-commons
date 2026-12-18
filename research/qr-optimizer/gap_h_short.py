"""Shortest input at the optimum 26-H price. See GAP_H_SHORT.md."""
from pathlib import Path

from cuts import proofs
from gap_frontier import near
from emit import stream
from gap_h import packed
from optimize import HEADER, offers, certify
from paired import first
from transfer_floor import window

OUT = Path('out/gap-h-short')


def interiors(low=1867):
    """Keep every attainable pair of close prices and its shortest witness."""
    rows = near(1,47,49,{39:low},first_step=('±',b'\xb1'))
    if low==1867:
        assert len(rows)==38
    return {(x,y):word for (k,x,y),word in rows.items()}


def endpoints():
    for c,x,other,w in (('”',b'\xa1\xb1','±',b'\xb1'),('亥',b'\xba\xa5','比',b'\x94\xe4')):
        choices = {a for a in offers(c,True)[x] if a[0]>0}
        assert choices=={(29,4),(29,13)}|({(30,13)} if c=='”' else set())
        assert all(e not in (29,30) for e,m in offers(other,True)[w])
    assert 16+HEADER[4][2]-(13+HEADER[13][2])==3
    assert all(18+(10*n+2)//3>8*n+3 for n in range(1,4))
    assert all(17+(11*n+1)//2>8*n+3 for n in range(1,6))
    assert all(18+(10*n+2)//3+20>8*n for n in range(4,9))


def lower(prices):
    endpoints()
    cases = []
    for (x,y),(text,raw) in prices.items():
        score = 47*x-49*y
        if score<2014:
            continue
        d = x-y
        assert d%2==0
        p = (260-12-d)//2
        r = 4765-y-47*p+56
        assert r+3<47
        if r>=0:
            cases.append((d,y,len(text),p,r))
    assert sorted(cases)==[(108,1493+8*i,43+i,70,38-8*i) for i in range(5)]+[
                          (110,1563,44,69,15),(110,1571,45,69,7)]
    print('Gain, paired bits, shortest interior, packed segments, surplus',sorted(cases))
    left = []
    for d,y,n,p,r in cases:
        for j in range(r//11+1):
            for h in range((r-11*j)//27+1):
                for a in range(3+2*h):
                    # At most two free Alphanumeric endpoints in the whole symbol.
                    if a+11*j+27*h>r:
                        continue
                    f = max(0,a-2*h)
                    if a+11*j+27*h+12*max(0,j+f-4)>r:
                        continue
                    for t in range(1,p+1):
                        if 3*t-a-2*j>p or (p-3*t+a+2*j)%2:
                            continue
                        length = n+9*p-7*t-2+3*j+5*h
                        if length<499:
                            left.append((length,d,y,n,p,r,j,h,a,t))
    assert left==[(498,110,1563,44,69,15,1,0,1,24)]
    print('Only count profile below 499',left[0])
    assert (15-11-1)%12!=0
    print('Unspendable surplus',15-11-1,'minimum scalars 499')


def example(core):
    t,r = core
    assert (len(t),len(r))==(44,83)
    d = '0'*9
    group = d+'A'+d
    left = 'A'+d+'a'+'a'.join([group]*10)
    center = '0'*5
    right = 'a'.join([group]*12)
    prefix = left+'Ą'+center
    data = left.encode()+b'\xc0'+center.encode()
    text,raw = prefix+t+right,data+r+right.encode()
    assert (len(text),len(raw))==(499,538)
    marked = 'Ą'+t,b'\xc0'+r
    assert tuple(proofs(*marked))[2]['bits']==1713
    assert window(marked)[0][0,0][1]==1591
    for j,target in ((1,3174),(2,3312)):
        cost = packed(left,j,False,True)+packed(center,j,True,True)+packed(right,j,True,False)
        assert cost==target
        print('Independent exterior',j,cost)
    OUT.mkdir(exist_ok=True,parents=True)
    print('Scalars',len(text),'bytes',len(raw),flush=True)
    for name,solver,ver,bits in (('previous',certify,28,5025),('paired',first,26,4765)):
        v,p,image = solver(text,raw,'H')
        assert (v,p.bits)==(ver,bits)
        assert len(stream(v,p.segments))==bits
        dest = OUT/name
        dest.with_suffix('.png').write_bytes(image)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
        print(name,v,'bits',bits,'both readers passed',flush=True)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    prices = interiors()
    lower(prices)
    example(prices[1673,1563])


if __name__=='__main__':
    verify()
