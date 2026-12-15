"""Price bound for the C, G, S, UTF-8 order. See SWAP_PRICE.md."""
from math import inf
from subprocess import run

from cuts import factors
from emit import render, stream
from hanzi_swap import example, groups
from hanzi_exit import check_exit
from larger import TMP, tables
from mappings import CODECS, HANZI, clean, units
from optimize import HEADER, capacity, certify, solve
from pair_l import catalogue, checked_distances, PAGES
from projection import floor


def profiles():
    x,z=capacity(9,'Q')+1,capacity(10,'Q')
    assert (x,z)==(1057,1232)
    h=4*12+2*(HEADER[4][0]+HEADER[13][0])
    assert h==104
    # Exhaust the tiny integer optimization in the ASCII completion test.
    for L in range(401):
        for r in range(48):
            best=max(8*j+min((L-24*j)//3,r) for j in range(L//24+1))
            assert best==min(L//3,8*(L//24)+r)
    rows=[]
    ascii_rows=[]
    for n in range(2,(459-h)//13+1):
        for m in range(1,(459-h-13*n)//8+1):
            for b in range(2,(459-h-13*n-8*m)//8+1):
                for s in range((b+3)//4,b//2+1):
                    N=2*n+m+b
                    T=n+m+s
                    # The all-implicit copy and count-width hypotheses.
                    assert 8*N+12*T+(N-T)<x and N<256
                    g=8*N+24*T
                    # For any ASCII, q pays for all of it, including
                    # headers of optional extra segments at either end.
                    q=459-h-13*n-8*(m+b)
                    ascii_max=3*q//10
                    assert N+ascii_max<256
                    if q>=8 and g+q>=x:
                        direct=8*N+12*T+(N-T)+20*ascii_max
                        runs=8*N+24*min(T,2*(N-T)+1)+q
                        ascii_rows.append((b,m,min(direct,runs)))
                    if g<x or 8*N+15*(N-T)-4*((g-x)%3)<4*x-3*z:
                        continue
                    rows.append((b,s,n,m))
    assert len(ascii_rows)==2336
    assert min(m for _,m,_ in ascii_rows)==2
    assert max(b for b,_,_ in ascii_rows)==26
    assert max(cost for _,_,cost in ascii_rows)==1037<x
    print(len(ascii_rows),'ASCII count profiles, implicit copy at most 1037 bits',flush=True)
    assert len(rows)==1266 and max(b for b,*_ in rows)==26
    print(len(rows),'count profiles, UTF-8 at most 26 bytes',flush=True)


def alignment(table):
    check_exit()
    longer,shorter,first=set(),set(),set()
    starts,followers=set(),set()
    for i in range(128):
        c=chr(i)
        if clean(c):
            assert set(units(c))==set(CODECS) and set(units(c).values())=={c.encode()}
    for mode in (1,2):
        for n in range(1,256):
            body=(10*n+2)//3 if mode==1 else (11*n+1)//2
            assert 3*body>=10*n and 8<=HEADER[mode][0]+body<=20*n
    with table.open() as rows:
        for line in rows:
            a,b,page,mode,mask,hit=line.split()
            x,y=bytes.fromhex(a),bytes.fromhex(b)
            p=int(page)
            assignments=int(mask)
            if p==26:
                assert len(y)>=len(x)
                if x==y:
                    assert assignments==1<<26
                else:
                    assert not assignments&(1<<26)
            if mode=='13' or p==26:
                first.add(y[0])
            if mode=='13':
                assert len(x)>=len(y) or not y.endswith(x)
                if len(x)>len(y) and x.startswith(y):
                    longer.add((p,a,b))
                if len(x)<len(y) and y.startswith(x):
                    shorter.add(y[len(x):].hex())
                if int(hit):
                    assert x!=y and not x.endswith(b'\xa4')
            if p in PAGES:
                assert len(y)==1
                if len(x)>1:
                    assert all(not assignments&(1<<v) for v in PAGES)
                if len(x)==2 and min(x)>=128 and assignments&((1<<20)|(1<<29)):
                    followers.add((p,assignments,x[0]))
                    if x.startswith(y):
                        starts.add((p,assignments,x[1]))
    # An eligible first active C cell followed by another C word
    # cannot be in a pure native block of length at least two.
    assert starts=={(9,1<<29,0xae),(15,1<<29,0xb1),(21,1<<29,0xa6)}
    assert starts.isdisjoint(followers)
    assert longer=={(29,'e7bc82','e7bc')} and 0x82 not in first
    assert shorter=={'a6','ae','b1'}
    print('No Hanzi departure from alignment can finish',flush=True)


def export(table,destination):
    _,pages=catalogue(table)
    assert set(PAGES)==set(range(3,25))-{14,19,20}
    with destination.open('w') as stream:
        for p,row in sorted(pages.items()):
            for weighted in (False,True):
                single,pair=checked_distances([(x[::-1],y[0],d if weighted else 1)
                    for x,y,d in row if min(x)>=128])
                for i,cost in enumerate(single):
                    if cost<inf:
                        assert cost<=510
                        print(p,int(weighted),i,0,0,cost,file=stream)
                for (i,j,wrap),cost in sorted(pair.items()):
                    print(p,int(weighted),i,j,int(wrap),cost,file=stream)


def witness():
    text,raw=example('Q')
    assert not any(c.isascii() for c in text)
    (page,_,c),(_,_,g),(_,_,s),(_,_,u)=groups('Q')
    assert page in PAGES and s==b'\xa1\xa4' and all((c,g,s,u))
    sizes=[1]*len(c)+[2]*((len(g)+len(s))//2)+[len(a.encode()) for a in u.decode()]
    ((_,words),)=factors(text,raw,False)
    lead=0
    for i,((x,_),y) in enumerate(zip(words,sizes,strict=True)):
        lead+=len(x)-y
        assert lead>0 if i+1<len(text) else lead==0
    # Independently reconstruct the reverse greedy blocks and both
    # savings from the witness's unique base spelling.
    blocks=[]
    for c,(word,_) in reversed(list(zip(text,words,strict=True))):
        mask={e for e,a in units(c).items() if a==word}
        native=len(word)==2 and word in (units(c).get(20),HANZI.get(c))
        if not blocks or not mask&blocks[-1][0]:
            blocks.append([mask,0,0])
        blocks[-1][0]&=mask
        blocks[-1][1]+=1
        blocks[-1][2]+=native
    joins=len(text)-len(blocks)
    d=24*joins
    f=32*joins
    for pages,count,k in blocks:
        f+=3*k
        if count==k:
            assert pages in ({20},{29})
            d+=max(0,3*k-4*(pages=={29}))
            f+=6 if pages=={20} else 2
    assert (joins,d,f)==(4,98,186)
    assert 8*len(text)-f+d==1238-1070==168
    print('Witness has strict lead across',len(text)-1,'interior cuts',flush=True)


def ascii_witness():
    # The original 460-bit example has two spare middle bits. A trailing
    # byte moves it outside version 10, so check it at its own thresholds.
    text,raw=example('Q')
    text+='z'
    raw+=b'z'
    v,base,_=certify(text,raw,'Q',False)
    w,expanded,_=certify(text,raw,'Q',True)
    assert (v,w,base.bits,expanded.bits)==(11,5,1238,468)
    assert solve(text,raw,0,False).bits==1070
    assert floor(text,raw,0)==468
    c,g,s,(page,mode,u)=groups('Q')
    assert expanded.segments==(c,g,s,(page,mode,u+b'z'))
    print('ASCII control X=1070 Z=1238 Y=468',flush=True)

    text,raw=example('Q')
    text,raw='123'+text+'456',b'123'+raw+b'456'
    v,base,_=certify(text,raw,'Q',False)
    w,expanded,_=certify(text,raw,'Q',True)
    assert (v,w,base.bits,expanded.bits)==(11,6,1280,508)
    assert solve(text,raw,0,False).bits==1110
    numeric=[(0,1,b'123'),*groups('Q'),(26,1,b'456')]
    assert floor(text,raw,0)==len(stream(w,numeric))==508
    render(text,raw,'Q',w,numeric)
    print('Numeric ends X=1110 Z=1280 Y=508',flush=True)


def inputs():
    profiles()
    witness()
    ascii_witness()
    TMP.mkdir(exist_ok=True)
    table,prices=TMP/'swap-words.txt',TMP/'swap-pairs.txt'
    tables(table)
    alignment(table)
    export(table,prices)
    return table,prices


def check_log(ceiling,log,ascii_ends=False):
    lines=log.splitlines()
    assert lines and lines[-1].startswith('UTF-8 ')
    print(log,end='',flush=True)
    if ceiling in (460,468):
        assert 'Survivor 5 12 15 15 98 186' in lines
    else:
        # This includes possible exterior aligned suffixes. We must
        # reject even raw terminal contacts before a final price test.
        assert len(lines)==55 and lines[-1].startswith('UTF-8 26 13 ')
        assert len({tuple(line.split()[1:3]) for line in lines})==55
        assert all(line.endswith('terminals 0') for line in lines)
        expected=310481 if ascii_ends else {459:166952,451:19344}[ceiling]
        assert int(lines[-1].split()[6])==expected
        print('No terminal contact at ceiling',ceiling,'ASCII' if ascii_ends else 'non-ASCII',flush=True)


def verify():
    table,prices=inputs()
    program=TMP/'swap-price'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'swap_price.cpp','-o',program],check=True)
    checks=[(460,10,False),(459,26,False),(451,26,False),
            (468,10,True),(459,26,True)]
    for ceiling,b,ascii_ends in checks:
        args=[program,str(ceiling),str(b),'3','24',prices]
        if ascii_ends:
            args.append('ascii')
        with table.open() as data:
            result=run(args,stdin=data,check=True,text=True,capture_output=True)
        check_log(ceiling,result.stdout,ascii_ends)
    print('Excluded through 459 in the stated family')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
