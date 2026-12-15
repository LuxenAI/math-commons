"""Price bound for the C, G, S, UTF-8 order. See SWAP_PRICE.md."""
from math import inf
from subprocess import run

from cuts import factors
from hanzi_swap import example, groups
from hanzi_exit import check_exit
from larger import TMP, tables
from optimize import HEADER, capacity
from pair_l import catalogue, checked_distances, PAGES


def profiles():
    x,z=capacity(9,'Q')+1,capacity(10,'Q')
    assert (x,z)==(1057,1232)
    h=4*12+2*(HEADER[4][0]+HEADER[13][0])
    assert h==104
    rows=[]
    for n in range(2,(459-h)//13+1):
        for m in range(1,(459-h-13*n)//8+1):
            for b in range(2,(459-h-13*n-8*m)//8+1):
                for s in range((b+3)//4,b//2+1):
                    N=2*n+m+b
                    T=n+m+s
                    # The all-implicit copy and count-width hypotheses.
                    assert 8*N+12*T+(N-T)<x and N<256
                    g=8*N+24*T
                    if g<x or 8*N+15*(N-T)-4*((g-x)%3)<4*x-3*z:
                        continue
                    rows.append((b,s,n,m))
    assert len(rows)==1266 and max(b for b,*_ in rows)==26
    print(len(rows),'count profiles, UTF-8 at most 26 bytes',flush=True)


def alignment(table):
    check_exit()
    longer,shorter,first=set(),set(),set()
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
    print('Witness has strict lead across',len(text)-1,'interior cuts',flush=True)


def inputs():
    profiles()
    witness()
    TMP.mkdir(exist_ok=True)
    table,prices=TMP/'swap-words.txt',TMP/'swap-pairs.txt'
    tables(table)
    alignment(table)
    export(table,prices)
    return table,prices


def check_log(ceiling,log):
    lines=log.splitlines()
    assert lines and lines[-1].startswith('UTF-8 ')
    print(log,end='',flush=True)
    if ceiling==460:
        assert 'Survivor 5 12 15 15 98 186' in lines
    else:
        # This includes possible exterior aligned suffixes. We must
        # reject even raw terminal contacts before a final price test.
        assert len(lines)==55 and lines[-1].startswith('UTF-8 26 13 ')
        assert len({tuple(line.split()[1:3]) for line in lines})==55
        assert all(line.endswith('terminals 0') for line in lines)
        assert int(lines[-1].split()[6])=={459:166952,451:19344}[ceiling]
        print('No terminal contact at ceiling',ceiling,flush=True)


def verify():
    table,prices=inputs()
    program=TMP/'swap-price'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'swap_price.cpp','-o',program],check=True)
    for ceiling,b in [(460,10),(459,26),(451,26)]:
        with table.open() as data:
            result=run([program,str(ceiling),str(b),'3','24',prices],stdin=data,
                       check=True,text=True,capture_output=True)
        check_log(ceiling,result.stdout)
    print('Excluded through 459 in the stated family')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
