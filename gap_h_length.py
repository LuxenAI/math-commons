"""Shortest H examples at K = 39 at every possible price. See GAP_H_LENGTH.md."""
from pathlib import Path

from cuts import factors, proofs
from emit import stream
from gap_h import packed
from gap_h_short import endpoints, interiors
from optimize import certify, offers
from paired import first
from projection import units
from transfer_floor import window

OUT = Path('out/gap-h-length')
LIMIT = {4765:499,4766:498,4767:490,4768:489}


def budgets(prices,total):
    for (x,y),(text,raw) in sorted(prices.items()):
        if 47*x-49*y<47*5025-49*total-676:
            continue
        p = (5025-total-(x-y)-12+1)//2
        while True:
            loss = x-y+12+2*p-(5025-total)
            r = total-y-47*p+56
            if r+4*loss<0:  # increasing p reduces this by 39
                break
            assert 0<=loss<=5 and p>0
            yield y,len(text),p,loss,r
            p += 1


def profiles(prices,total):
    for y,n,p,loss,r in budgets(prices,total):
        hbits,hchars = (27,5) if loss<=1 else (16,3)
        for j in range((r+4*loss)//11+1):
            for h in range((r+4*loss-11*j)//hbits+1):
                for a in range(3+2*h):
                    f = max(0,a-2*h)
                    joins = max(0,j+f-4) if loss<=1 else 0
                    if r+4*loss<a+11*j+hbits*h+12*joins:
                        continue
                    for t in range(1,p+1):
                        twice = p-3*t+a+2*j
                        if twice<0 or twice%2:
                            continue
                        size = n+9*p-7*t-2+3*j+hchars*h-loss
                        if size>=LIMIT[total]:
                            continue
                        assert h==twice==0 and loss<=1
                        yield y,p,loss,r,t,j,a,joins,size


def exclude(total,row):
    y,p,loss,r,t,j,a,joins,size = row
    for rebate in ((0,3,4) if loss else (0,)):
        least = size+loss-int(bool(rebate))
        extra = LIMIT[total]-1-least
        if extra<0:
            continue
        # At most two extra scalars. Even with both, no pure N can reach N8.
        assert extra<=2 and 4+extra<8
        spare = r-a-11*j+rebate-12*joins
        costs = {0}
        for k in range(extra):
            # The first A extension costs 5. The second can cost 6.
            increments = {0,3,4,5,8,28}|({6} if k else set())
            costs = {c+z for c in costs for z in increments}
        assert all(spare<c or (spare-c)%12 for c in costs)


def lower(prices):
    endpoints()
    assert all(18+(10*n+2)//3-(8*n+3)>5 for n in (1,2))
    assert 18+10-(24+3)==1
    assert all(17+(11*n+1)//2-(8*n+3)>5 for n in (1,2,3))
    assert all(17+(11*n+1)//2-(8*n+3)>1 for n in (4,5))
    assert all(18+(10*n+2)//3+20-8*n>1 for n in range(3,8))
    print('Columns y, P, L, R, T, J, A, internal joins, scalar floor')
    for total,expected in zip(LIMIT,(1,1,3,4),strict=True):
        rows = sorted(profiles(prices,total))
        assert len(rows)==expected
        for row in rows:
            exclude(total,row)
            print(total,'excluded',row)
        print('Price',total,'scalar floor',LIMIT[total],flush=True)


def example(core,total):
    t,r = core
    d = '0'*9
    g,w = d+'A'+d,d+'AA'+d
    s = '0'*4
    if total==4766:
        prefix = 'A'+d+'a'+'a'.join([g]*21)+'Ą'+g
        right = '000'
    elif total==4767:
        prefix = 'A'+d+'Ą'+g+'€'+g+'Ą'+g+'€'+'a'.join([g]*7)+'Ą'+s+'0'
        right = 'a'.join([g]*11+[d+'A'])
    else:
        assert total==4768
        prefix = 'A'+d+'Ą'+s+'€'+'a'.join([g[1:],w,w]+[g]*7)+'Ą'+s
        right = 'a'.join([g]*11+[s])
    data = bytes({'€':128,'Ą':192}.get(c,ord(c)) for c in prefix)
    assert ''.join(c for c in prefix if not c.isascii())=='Ą€'*prefix.count('€')+'Ą'
    for i,c in enumerate(prefix):
        word = data[i:i+1]
        raw_start = [w for w in offers(c,True) if data.startswith(w,i)]
        assert raw_start==[word]
        reader = set(units(data[i:i+4]).get(c,()))
        assert reader and all(n==1 for n,e in reader)
        if not c.isascii():
            labels = {15} if c=='Ą' else {21,23,24}
            assert reader=={(1,e) for e in labels}
            assert set(offers(c,True)[word])=={(e,4) for e in labels}
    text,raw = prefix+t+right,data+r+right.encode()
    assert len(text)==LIMIT[total] and len(raw)==len(text)+39
    pieces = prefix.replace('€','Ą').split('Ą')+[right]
    independent(('Ą'+t,b'\xc0'+r),pieces,total)
    print('Scalars',len(text),'bytes',len(raw),flush=True)
    for name,solver,ver,bits in (('previous',certify,28,5025),('paired',first,26,total)):
        v,p,image = solver(text,raw,'H')
        assert (v,p.bits)==(ver,bits)
        assert len(stream(v,p.segments))==bits
        dest = OUT/f'{total}-{name}'
        dest.with_suffix('.png').write_bytes(image)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
        print(name,v,'bits',bits,'both readers passed',flush=True)


def independent(marked,pieces,total):
    t,r = marked
    assert t.endswith('比亥') and r.endswith(b'\x94\xe4\xba\xa5')
    assert all(set(offers(c,True))=={c.encode()} for c in '0Aa')
    for i in range(len(r)-3,len(r)):
        for c in '0Aa':
            data = r+pieces[-1].encode()
            assert not any(i+n>=len(r) for n,e in units(data[i:i+4]).get(c,()))
    px = tuple(proofs(t,r))[2]['bits']
    py = window(marked)[0][0,0][1]
    extras = 40*(len(pieces)-3)
    tiny = total==4766
    if tiny:
        assert pieces[-1]=='000'
        # Every aligned last Byte on 29 could change to isolated Hanzi for -3.
        (row,) = factors(t,r,True)
        guess,chain = row
        assert not guess and chain[-1]==(b'\xba\xa5',{(29,4),(29,13)})
        assert all(e!=29 for e,m in chain[-2][1])
        assert window((t+'000',r+b'000'))[0][0,0][1]==py+26
    for j,price,want in ((1,py,total),(2,px,5025)):
        costs = [packed(s,j,i!=0,i!=len(pieces)-1) for i,s in enumerate(pieces)]
        if tiny:
            costs[-1] = 26 if j==1 else 27
        assert sum(costs)+extras+price==want
        print('Width',j,'marked part',price,'additional marks',extras,'ASCII',costs)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    prices = interiors()
    lower(prices)
    OUT.mkdir(exist_ok=True,parents=True)
    for total in (4766,4767,4768):
        y = 1571 if total==4766 else 1563
        example(prices[y+110,y],total)


if __name__=='__main__':
    verify()
